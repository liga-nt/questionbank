<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { session } from '$lib/stores/session';
  import { db } from '$lib/firebase/client';
  import { collection, getDocs, query, where } from 'firebase/firestore';
  import { getStorage, ref, getDownloadURL } from 'firebase/storage';

  let questions = [];
  let loading = true;
  let imageUrls = {};

  onMount(async () => {
    if (!$session.loggedIn) {
      goto('/login');
      return;
    }

    await loadAcceptedQuestions();
  });

  async function loadAcceptedQuestions() {
    loading = true;
    try {
      const q = query(
        collection(db, 'generatedQuestions'),
        where('reviewStatus', '==', 'approved')
      );

      const snapshot = await getDocs(q);
      questions = snapshot.docs.map(doc => ({
        id: doc.id,
        ...doc.data()
      }));

      loadImages();
    } catch (error) {
      console.error('Error loading accepted questions:', error);
    } finally {
      loading = false;
    }
  }

  async function loadImages() {
    const storage = getStorage();
    for (const question of questions) {
      if (question.hasImage && question.imageReference) {
        try {
          const storagePath = question.imageReference.includes('/')
            ? question.imageReference
            : `questions/images/${question.imageReference}`;
          imageUrls[question.id] = await getDownloadURL(ref(storage, storagePath));
        } catch (err) {
          console.error(`Error loading image for ${question.id}:`, err);
        }
      }
    }
    // trigger reactivity
    imageUrls = { ...imageUrls };
  }
</script>

<div class="container mx-auto px-4 py-8">
  <div class="mb-8">
    <h1 class="text-3xl font-bold mb-2">Accepted Questions</h1>
    <p class="text-gray-600">Questions that have been reviewed and approved</p>
  </div>

  {#if loading}
    <div class="flex justify-center items-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
    </div>
  {:else if questions.length === 0}
    <div class="bg-white shadow-md rounded-lg p-12 text-center">
      <p class="text-gray-500 text-lg">No accepted questions yet.</p>
    </div>
  {:else}
    <div class="mb-4 text-sm text-gray-600">
      {questions.length} accepted {questions.length === 1 ? 'question' : 'questions'}
    </div>

    <div class="space-y-6">
      {#each questions as question}
        <div class="bg-white shadow-md rounded-lg p-6">
          <div class="flex items-center justify-between mb-4">
            <div class="flex items-center space-x-3">
              <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                Accepted
              </span>
              {#if question.hasImage}
                <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                  Has Image
                </span>
              {/if}
            </div>
            <span class="text-xs text-gray-400 font-mono">{question.id}</span>
          </div>

          {#if question.hasImage && imageUrls[question.id]}
            <div class="mb-4 rounded-md overflow-hidden border border-gray-200">
              <img
                src={imageUrls[question.id]}
                alt="Question image"
                class="max-w-full h-auto max-h-64 object-contain"
              />
            </div>
          {:else if question.imageDescriptor}
            <div class="mb-4 p-3 bg-yellow-50 border border-yellow-200 rounded-md">
              <p class="text-xs font-semibold text-yellow-700 uppercase tracking-wide mb-1">Image Needed</p>
              <p class="text-sm text-yellow-800">{question.imageDescriptor}</p>
            </div>
          {/if}

          <p class="text-gray-800 whitespace-pre-wrap leading-relaxed mb-4">
            {question.questionText}
          </p>

          <div class="space-y-2">
            {#each question.options as option}
              <div
                class="flex items-start p-3 rounded-md border-2 {option.letter === question.correctAnswer
                  ? 'border-green-500 bg-green-50'
                  : 'border-gray-200 bg-gray-50'}"
              >
                <span
                  class="inline-flex items-center justify-center w-7 h-7 rounded-full text-sm font-bold flex-shrink-0 mr-3 {option.letter === question.correctAnswer
                    ? 'bg-green-500 text-white'
                    : 'bg-gray-200 text-gray-700'}"
                >
                  {option.letter}
                </span>
                <div class="flex-1">
                  <p class="text-gray-800">{option.text}</p>
                  {#if option.letter === question.correctAnswer}
                    <span class="inline-block mt-0.5 text-xs font-medium text-green-700">Correct Answer</span>
                  {/if}
                </div>
              </div>
            {/each}
          </div>

          <div class="mt-4 flex items-center justify-between">
            {#if question.reviewedBy}
              <p class="text-xs text-gray-400">
                Approved by {question.reviewedBy}{question.reviewedAt ? ` on ${new Date(question.reviewedAt.toDate()).toLocaleDateString()}` : ''}
              </p>
            {/if}
            {#if question.sourceQuestionId}
              <a
                href="/review/{question.sourceQuestionId}"
                class="text-sm text-blue-600 hover:text-blue-800"
              >
                View source question →
              </a>
            {/if}
          </div>
        </div>
      {/each}
    </div>
  {/if}
</div>
