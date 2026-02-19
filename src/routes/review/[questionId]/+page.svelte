<script>
  import { onMount, onDestroy } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { session } from '$lib/stores/session';
  import { db, functions } from '$lib/firebase/client';
  import { doc, getDoc, getDocs, onSnapshot, collection, query, where, orderBy } from 'firebase/firestore';
  import { httpsCallable } from 'firebase/functions';
  import QuestionDisplay from '$lib/components/QuestionDisplay.svelte';
  import ModelAnalysisTile from '$lib/components/ModelAnalysisTile.svelte';
  import QuestionEditor from '$lib/components/QuestionEditor.svelte';

  let question = null;
  let loading = true;
  let questionLoaded = false;
  let mounted = false;

  // Nav bar: lightweight list of all questions for horizontal navigation
  let allQuestions = [];

  // Svelte action: scrolls the active nav pill into view when it changes.
  function scrollIfActive(node, isActive) {
    if (isActive) {
      requestAnimationFrame(() => {
        node.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'instant' });
      });
    }
    return {
      update(isActive) {
        if (isActive) {
          requestAnimationFrame(() => {
            node.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'instant' });
          });
        }
      }
    };
  }

  // Left column: model question analysis
  let activeModel = 'claude';
  let generatingAnalysis = false;
  let analysisData = null;

  // Right column: generated questions (multiple variants per model)
  let customInstructions = '';
  let generatingQuestion = false;
  let generatedQuestions = [];    // all variants for activeModel, sorted by generatedAt
  let activeVariant = 0;          // index into generatedQuestions — the tab shown in the editor
  let pendingNewVariantId = null; // set when "generate another" is in-flight; auto-switches tab on arrival
  let generatedAnalysisData = null;
  let genAnalysisLoading = false;

  // Firestore unsubscribe handles stored in a plain object so Svelte doesn't
  // track property mutations as reactive dependencies.
  let unsubAnalysis = null;
  const listeners = { genQuestions: null, genAnalysis: null };

  $: questionId = $page.params.questionId;

  // Derived: the variant currently shown in the editor
  $: generatedQuestion = generatedQuestions[activeVariant] || null;

  // Reload the question doc (and its analysis listener) whenever questionId changes.
  // Handles both the initial page load and client-side nav-bar navigation.
  $: if (mounted && questionId) { loadQuestion(); }

  // When activeModel (or questionId) changes, tear down and restart the collection listener.
  // Body is in a function so Svelte doesn't treat the assigned variables as dependencies
  // of this reactive block (imperative $: blocks add every referenced variable as a dep).
  $: if (questionLoaded) {
    resetAndListenGenQuestions(questionId, activeModel);
  }

  function resetAndListenGenQuestions(qId, model) {
    if (listeners.genQuestions) { listeners.genQuestions(); listeners.genQuestions = null; }
    if (listeners.genAnalysis) { listeners.genAnalysis(); listeners.genAnalysis = null; }
    generatedQuestions = [];
    generatedAnalysisData = null;
    activeVariant = 0;
    activeAnalysisId = null;
    pendingNewVariantId = null;
    listenGenQuestions(qId, model);
  }

  // Auto-switch to a newly-generated variant once it arrives via the snapshot.
  // Same pattern: writes are inside the function body, not visible to the $: dep scan.
  $: if (pendingNewVariantId && generatedQuestions.length > 0) {
    switchToPendingVariant();
  }

  function switchToPendingVariant() {
    const idx = generatedQuestions.findIndex(q => q.id === pendingNewVariantId);
    if (idx !== -1) {
      activeVariant = idx;
      pendingNewVariantId = null;
    }
  }

  // Per-variant analysis listener: rebuild only when the active doc ID actually changes.
  // The ID guard prevents unnecessary teardown/rebuild when the collection snapshot
  // re-fires for unrelated field updates on the same doc.
  let activeAnalysisId = null;
  $: setupGenAnalysisListener(generatedQuestion?.id || null);

  function setupGenAnalysisListener(genId) {
    if (genId === activeAnalysisId) return;
    if (listeners.genAnalysis) { listeners.genAnalysis(); listeners.genAnalysis = null; }
    generatedAnalysisData = null;
    activeAnalysisId = genId;
    if (!genId) return;
    listeners.genAnalysis = onSnapshot(
      doc(db, 'aiAnalysis', genId),
      (snapshot) => {
        if (snapshot.exists()) {
          const data = snapshot.data();
          generatedAnalysisData = { id: snapshot.id, ...data };
        } else {
          generatedAnalysisData = null;
        }
      },
      (error) => { console.error('aiAnalysis (generated) listener error:', error); }
    );
  }

  onMount(() => {
    if (!$session.loggedIn) {
      goto('/login');
      return;
    }
    loadNavQuestions();
    mounted = true;   // triggers the reactive $: if (mounted && questionId) block
  });

  onDestroy(() => {
    if (unsubAnalysis) unsubAnalysis();
    if (listeners.genQuestions) listeners.genQuestions();
    if (listeners.genAnalysis) listeners.genAnalysis();
  });

  async function loadQuestion() {
    loading = true;
    // Tear down the previous analysis listener before creating a new one
    // (important when navigating between questions via the nav bar).
    if (unsubAnalysis) { unsubAnalysis(); unsubAnalysis = null; }
    try {
      const questionDoc = await getDoc(doc(db, 'questions', questionId));
      if (!questionDoc.exists()) {
        console.error('Question not found');
        goto('/review');
        return;
      }
      question = { id: questionDoc.id, ...questionDoc.data() };

      // Live listener for model-question analysis (left column)
      unsubAnalysis = onSnapshot(doc(db, 'aiAnalysis', questionId), (snapshot) => {
        analysisData = snapshot.exists() ? snapshot.data() : null;
      }, (error) => {
        console.error('aiAnalysis listener error:', error);
      });

      // Triggers the reactive block above, which starts the collection listener
      questionLoaded = true;
    } catch (error) {
      console.error('Error loading question:', error);
    } finally {
      loading = false;
    }
  }

  // Fetch lightweight question list once for the horizontal nav bar.
  async function loadNavQuestions() {
    try {
      const q = query(collection(db, 'questions'), orderBy('block'), orderBy('questionId'));
      const snapshot = await getDocs(q);
      allQuestions = snapshot.docs.map(d => ({
        id: d.id,
        block: d.data().block,
        questionId: d.data().questionId
      }));
    } catch (err) {
      console.error('Error loading nav questions:', err);
    }
  }

  // --- Left column: generate analysis for the active model ---
  async function generateAnalysis() {
    generatingAnalysis = true;
    try {
      const analyzeQuestion = httpsCallable(functions, 'analyzeQuestion', { timeout: 300000 });
      await analyzeQuestion({
        questionId,
        models: [activeModel],
        analysisType: 'explanation',
        sourceCollection: 'questions'
      });
    } catch (error) {
      console.error('Error generating analysis:', error);
      alert('Failed to generate analysis. Please try again.');
    } finally {
      generatingAnalysis = false;
    }
  }

  // --- Collection listener: all generated-question variants for this question + model ---
  // Single where clause only — two equality where clauses require a composite index
  // that the emulator won't honour until restarted.  The model filter is cheap in JS.
  function listenGenQuestions(qId, model) {
    console.log('listenGenQuestions called', { qId, model });
    const q = query(
      collection(db, 'generatedQuestions'),
      where('sourceQuestionId', '==', qId)
    );
    listeners.genQuestions = onSnapshot(q, (snapshot) => {
      const docs = snapshot.docs
        .map(d => ({ id: d.id, ...d.data() }))
        .filter(d => d.sourceModel === model);
      // Sort by creation time so tabs are in generation order
      docs.sort((a, b) => (a.generatedAt?.toMillis?.() || 0) - (b.generatedAt?.toMillis?.() || 0));
      console.log('generatedQuestions snapshot', { total: snapshot.docs.length, filtered: docs.length, ids: docs.map(d => d.id) });
      generatedQuestions = docs;
    }, (error) => {
      console.error('generatedQuestions collection listener error:', error);
    });
  }

  // --- Compute the next variant doc ID (max existing numeric suffix + 1) ---
  function getNextVariantId() {
    const base = `${questionId}_${activeModel}`;
    const numbers = generatedQuestions.map(q => {
      if (q.id.startsWith(base + '_')) {
        const n = parseInt(q.id.slice(base.length + 1));
        return isNaN(n) ? 0 : n;
      }
      return 0; // legacy base-ID doc or non-numeric suffix
    });
    const max = numbers.length > 0 ? Math.max(...numbers) : 0;
    return `${base}_${max + 1}`;
  }

  // --- Right column: create a NEW variant ---
  async function generateNewQuestion() {
    const newId = getNextVariantId();
    console.log('generateNewQuestion called', { questionId, model: activeModel, newId });
    pendingNewVariantId = newId;
    generatingQuestion = true;
    try {
      const generate = httpsCallable(functions, 'generateNewQuestion', { timeout: 300000 });
      await generate({ questionId, model: activeModel, customInstructions, generatedQuestionId: newId });
      console.log('generateNewQuestion succeeded', { newId });
    } catch (error) {
      console.error('Error generating question:', error);
      pendingNewVariantId = null;
      alert('Failed to generate question. Please try again.');
    } finally {
      generatingQuestion = false;
    }
  }

  // --- Right column: overwrite (re-generate) the current variant ---
  async function regenerateQuestion() {
    if (!generatedQuestion) return;
    console.log('regenerateQuestion called', { generatedQuestionId: generatedQuestion.id });
    generatingQuestion = true;
    try {
      const generate = httpsCallable(functions, 'generateNewQuestion', { timeout: 300000 });
      await generate({ questionId, model: activeModel, customInstructions, generatedQuestionId: generatedQuestion.id });
      console.log('regenerateQuestion succeeded');
    } catch (error) {
      console.error('Error regenerating question:', error);
      alert('Failed to regenerate question. Please try again.');
    } finally {
      generatingQuestion = false;
    }
  }

  // --- Right column: generate analysis of the active variant ---
  async function generateGenAnalysis() {
    if (!generatedQuestion) return;
    genAnalysisLoading = true;
    try {
      const analyzeQuestion = httpsCallable(functions, 'analyzeQuestion', { timeout: 300000 });
      await analyzeQuestion({
        questionId: generatedQuestion.id,
        models: [activeModel],
        analysisType: 'explanation',
        sourceCollection: 'generatedQuestions'
      });
    } catch (error) {
      console.error('Error generating analysis for generated question:', error);
      alert('Failed to generate analysis.');
    } finally {
      genAnalysisLoading = false;
    }
  }
</script>

<div class="container mx-auto px-4 py-6">
  <!-- Back link -->
  <div class="mb-2">
    <button
      on:click={() => goto('/review')}
      class="text-blue-600 hover:text-blue-800 flex items-center text-sm"
    >
      ← Back to Questions
    </button>
  </div>

  <!-- Horizontal question nav bar -->
  {#if allQuestions.length > 0}
    <div class="mb-4 overflow-x-auto">
      <div class="flex items-center gap-x-1 py-1 min-w-max">
        {#each allQuestions as q, idx}
          {#if idx === 0 || allQuestions[idx - 1].block !== q.block}
            <span class="text-xs font-bold text-gray-400 uppercase px-1.5">B{q.block}</span>
          {/if}
          <a
            href="/review/{q.id}"
            use:scrollIfActive={q.id === questionId}
            class="px-2.5 py-1 rounded text-xs font-medium transition-colors {q.id === questionId
              ? 'bg-blue-600 text-white'
              : 'text-gray-600 hover:bg-gray-100'}"
          >Q{q.questionId}</a>
        {/each}
      </div>
    </div>
  {/if}

  {#if loading}
    <div class="flex justify-center items-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
    </div>

  {:else if question}
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">

      <!-- ============ LEFT COLUMN: Model Question ============ -->
      <div>
        <div class="mb-2">
          <h1 class="text-lg font-bold text-gray-800">Model Question</h1>
          <p class="text-xs text-gray-500">Original USMLE sample question</p>
        </div>

        <QuestionDisplay {question} />

        <!-- Model dropdown + Generate button -->
        <div class="bg-white shadow-md rounded-lg p-6 mb-4">
          <label for="model-select" class="block text-sm font-medium text-gray-700 mb-2">AI Model</label>
          <select
            id="model-select"
            bind:value={activeModel}
            class="w-full p-2 border border-gray-300 rounded-md bg-white text-gray-800 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 mb-4"
          >
            <option value="claude">Claude Sonnet 4.5</option>
            <option value="openai">GPT 4.1</option>
            <option value="deepseek">DeepSeek Reasoner</option>
          </select>
          <button
            on:click={generateAnalysis}
            disabled={generatingAnalysis}
            class="w-full px-4 py-2 rounded-md font-medium text-white transition-colors {generatingAnalysis
              ? 'bg-gray-300 cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700'}"
          >
            {generatingAnalysis ? 'Generating...' : 'Generate Analysis'}
          </button>
        </div>

        <!-- Analysis tile for active model (informational only) -->
        {#if analysisData && analysisData.responses && analysisData.responses[activeModel]}
          <ModelAnalysisTile
            model={activeModel}
            analysis={analysisData.responses[activeModel]}
            showSelect={false}
          />
        {:else if !generatingAnalysis}
          <div class="bg-gray-50 border border-gray-200 rounded-lg p-8 text-center">
            <p class="text-gray-500 text-sm">No prior analysis for this model. Click Generate above.</p>
          </div>
        {:else}
          <div class="bg-white shadow-md rounded-lg p-8 text-center">
            <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
            <p class="text-gray-500 text-sm">Generating analysis...</p>
          </div>
        {/if}
      </div>

      <!-- ============ RIGHT COLUMN: Generated Question ============ -->
      <div>
        <div class="mb-2">
          <h1 class="text-lg font-bold text-gray-800">Generated Question</h1>
          <p class="text-xs text-gray-500">AI-generated from model question + analysis</p>
        </div>

        {#if !(analysisData?.responses?.[activeModel]?.status === 'completed')}
          <!-- No completed analysis for this model yet -->
          <div class="bg-gray-50 border-2 border-dashed border-gray-300 rounded-lg p-10 text-center">
            <p class="text-gray-500 text-sm">Generate an analysis first, then generate a new question here</p>
          </div>

        {:else}
          <!-- Tab bar — visible once at least one variant exists -->
          {#if generatedQuestions.length > 0}
            <div class="flex items-center flex-wrap gap-1 mb-3">
              {#each generatedQuestions as gq, index}
                <button
                  on:click={() => { activeVariant = index; }}
                  class="px-3 py-1.5 rounded-md text-sm font-medium transition-colors {activeVariant === index
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}"
                >
                  Q{index + 1}{#if gq.reviewStatus === 'approved'} <span class={activeVariant === index ? 'text-green-200' : 'text-green-600'}>✓</span>{:else if gq.reviewStatus === 'rejected'} <span class={activeVariant === index ? 'text-red-200' : 'text-red-500'}>✗</span>{/if}
                </button>
              {/each}
              <button
                on:click={generateNewQuestion}
                disabled={generatingQuestion}
                class="px-3 py-1.5 rounded-md text-sm font-medium text-blue-600 border border-blue-300 hover:bg-blue-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {generatingQuestion && pendingNewVariantId ? '...' : '+ New'}
              </button>
            </div>
          {/if}

          {#if generatingQuestion && generatedQuestions.length === 0}
            <!-- First-time generating spinner -->
            <div class="bg-white shadow-md rounded-lg p-10 text-center">
              <div class="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600 mx-auto mb-3"></div>
              <p class="text-gray-600 text-sm">Generating new question...</p>
            </div>

          {:else if generatedQuestions.length === 0}
            <!-- No variants yet: first-time generation card -->
            <div class="bg-white shadow-md rounded-lg p-6">
              <p class="text-gray-600 text-sm mb-4">
                Ready to generate a new question using <strong>{activeModel}</strong>'s analysis.
              </p>
              <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 mb-1">Custom Instructions (optional)</label>
                <textarea
                  bind:value={customInstructions}
                  rows="3"
                  placeholder="Guide the generation, e.g. focus on a specific topic or adjust difficulty"
                  class="w-full p-3 border border-gray-300 rounded-md text-gray-800 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-y"
                />
              </div>
              <div class="text-center">
                <button
                  on:click={generateNewQuestion}
                  disabled={generatingQuestion}
                  class="px-6 py-3 rounded-lg font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
                >
                  Generate New Question
                </button>
              </div>
            </div>

          {:else if generatedQuestion}
            <!-- Re-generate + custom instructions — hidden once approved -->
            {#if generatedQuestion.reviewStatus !== 'approved'}
              <div class="mb-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
                <label class="block text-sm font-medium text-gray-700 mb-1">Custom Instructions (optional)</label>
                <textarea
                  bind:value={customInstructions}
                  rows="3"
                  placeholder="Guide the generation, e.g. focus on a specific topic or adjust difficulty"
                  class="w-full p-3 border border-gray-300 rounded-md text-gray-800 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-y"
                />
                <div class="text-center mt-3">
                  <button
                    on:click={regenerateQuestion}
                    disabled={generatingQuestion}
                    class="text-sm text-gray-500 hover:text-blue-600 disabled:opacity-50"
                  >
                    ↻ Re-generate
                  </button>
                </div>
              </div>
            {/if}

            <!-- Active variant's editor -->
            {#key `${generatedQuestion.id}_${generatedQuestion.generatedAt?.toMillis?.() || 0}`}
              <QuestionEditor question={generatedQuestion} />
            {/key}

            <!-- Analysis of active generated question -->
            <div class="mt-6">
              <h3 class="text-sm font-semibold text-gray-600 mb-2 uppercase tracking-wide">
                Analyze Generated Question
              </h3>
              <div class="bg-white shadow-md rounded-lg p-6 mb-4">
                <label for="gen-model-select" class="block text-sm font-medium text-gray-700 mb-2">AI Model</label>
                <select
                  id="gen-model-select"
                  bind:value={activeModel}
                  class="w-full p-2 border border-gray-300 rounded-md bg-white text-gray-800 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 mb-4"
                >
                  <option value="claude">Claude Sonnet 4.5</option>
                  <option value="openai">GPT 4.1</option>
                  <option value="deepseek">DeepSeek Reasoner</option>
                </select>
                <button
                  on:click={generateGenAnalysis}
                  disabled={genAnalysisLoading}
                  class="w-full px-4 py-2 rounded-md font-medium text-white transition-colors {genAnalysisLoading
                    ? 'bg-gray-300 cursor-not-allowed'
                    : 'bg-blue-600 hover:bg-blue-700'}"
                >
                  {genAnalysisLoading ? 'Generating...' : 'Generate Analysis'}
                </button>
              </div>

              {#if generatedAnalysisData && generatedAnalysisData.responses && Object.keys(generatedAnalysisData.responses).length > 0}
                {#each Object.keys(generatedAnalysisData.responses) as model}
                  <ModelAnalysisTile
                    {model}
                    analysis={generatedAnalysisData.responses[model]}
                    showSelect={false}
                  />
                {/each}
              {/if}
            </div>
          {/if}
        {/if}
      </div>
    </div>

  {:else}
    <div class="text-center py-12">
      <p class="text-gray-600">Question not found</p>
    </div>
  {/if}
</div>
