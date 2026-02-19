<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { session } from '$lib/stores/session';
  import { db } from '$lib/firebase/client';
  import { collection, getDocs, query, orderBy } from 'firebase/firestore';

  let questions = [];
  let filteredQuestions = [];
  let loading = true;
  let selectedBlock = 'all';

  onMount(async () => {
    if (!$session.loggedIn) {
      goto('/login');
      return;
    }

    await loadQuestions();
  });

  async function loadQuestions() {
    loading = true;
    try {
      const q = query(
        collection(db, 'questions'),
        orderBy('block'),
        orderBy('questionId')
      );

      const snapshot = await getDocs(q);
      questions = snapshot.docs.map(doc => ({
        id: doc.id,
        ...doc.data()
      }));

      filterQuestions();
    } catch (error) {
      console.error('Error loading questions:', error);
    } finally {
      loading = false;
    }
  }

  function filterQuestions() {
    if (selectedBlock === 'all') {
      filteredQuestions = questions;
    } else {
      filteredQuestions = questions.filter(q => q.block === parseInt(selectedBlock));
    }
  }

  $: if (selectedBlock) filterQuestions();
</script>

<div class="container mx-auto px-4 py-8">
  <div class="mb-8">
    <h1 class="text-3xl font-bold mb-2">USMLE Question Review</h1>
    <p class="text-gray-600">Select a question to review and analyze with AI models</p>
  </div>

  {#if loading}
    <div class="flex justify-center items-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
    </div>
  {:else}
    <div class="mb-6">
      <label for="block-filter" class="block text-sm font-medium text-gray-700 mb-2">
        Filter by Block
      </label>
      <select
        id="block-filter"
        bind:value={selectedBlock}
        class="mt-1 block w-48 rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
      >
        <option value="all">All Blocks</option>
        <option value="1">Block 1</option>
        <option value="2">Block 2</option>
        <option value="3">Block 3</option>
      </select>
    </div>

    <div class="bg-white shadow-md rounded-lg overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Question ID
            </th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Block
            </th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Preview
            </th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Actions
            </th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
          {#each filteredQuestions as question}
            <tr class="hover:bg-gray-50">
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                Q{question.questionId}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {question.block}
              </td>
              <td class="px-6 py-4 text-sm text-gray-700">
                <div class="max-w-2xl truncate">
                  {question.questionText.substring(0, 150)}...
                </div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <button
                  on:click={() => goto(`/review/${question.id}`)}
                  class="text-blue-600 hover:text-blue-900"
                >
                  Review →
                </button>
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>

    <div class="mt-4 text-sm text-gray-600">
      Showing {filteredQuestions.length} of {questions.length} questions
    </div>
  {/if}
</div>
