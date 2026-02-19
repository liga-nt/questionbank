<script>
  import { onMount } from 'svelte';
  import { getStorage, ref, getDownloadURL } from 'firebase/storage';

  export let question;

  let imageUrl = null;
  let imageLoading = false;
  let imageError = null;

  onMount(() => {
    if (question.hasImage && question.imageReference) {
      loadImage();
    }
  });

  async function loadImage() {
    imageLoading = true;
    try {
      const storage = getStorage();
      const storagePath = question.imageReference.includes('/')
        ? question.imageReference
        : `questions/images/${question.imageReference}`;
      const imageRef = ref(storage, storagePath);
      imageUrl = await getDownloadURL(imageRef);
    } catch (error) {
      imageError = 'Image not yet uploaded to Storage';
      console.error('Image load error:', error);
    } finally {
      imageLoading = false;
    }
  }
</script>

<div class="bg-white shadow-md rounded-lg p-6 mb-6">
  <div class="mb-4">
    <div class="flex items-center justify-between mb-2">
      <h2 class="text-xl font-semibold text-gray-900">
        Question {question.questionId} (Block {question.block})
      </h2>
      {#if question.hasImage}
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
          Has Image
        </span>
      {/if}
    </div>
  </div>

  <div class="prose max-w-none mb-6">
    <p class="text-gray-700 whitespace-pre-wrap leading-relaxed">
      {question.questionText}
    </p>
  </div>

  <div class="space-y-3">
    <h3 class="text-sm font-medium text-gray-900 uppercase tracking-wide">Answer Options:</h3>
    {#each question.options as option}
      <div
        class="flex items-start p-3 rounded-md border-2 {option.letter === question.correctAnswer
          ? 'border-green-500 bg-green-50'
          : 'border-gray-200 bg-gray-50'}"
      >
        <div class="flex-shrink-0 mr-3">
          <span
            class="inline-flex items-center justify-center w-8 h-8 rounded-full text-sm font-bold {option.letter ===
            question.correctAnswer
              ? 'bg-green-500 text-white'
              : 'bg-gray-300 text-gray-700'}"
          >
            {option.letter}
          </span>
        </div>
        <div class="flex-1">
          <p class="text-gray-800">{option.text}</p>
          {#if option.letter === question.correctAnswer}
            <span class="inline-block mt-1 text-xs font-medium text-green-700">
              ✓ Correct Answer
            </span>
          {/if}
        </div>
      </div>
    {/each}
  </div>

  {#if question.hasImage}
    <div class="mt-6">
      {#if imageLoading}
        <div class="flex justify-center items-center py-8 bg-gray-100 rounded-md">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      {:else if imageUrl}
        <div class="rounded-md overflow-hidden border border-gray-200">
          <img
            src={imageUrl}
            alt="Question {question.questionId} image"
            class="max-w-full h-auto"
          />
        </div>
        <p class="mt-2 text-xs text-gray-500 font-mono">{question.imageReference}</p>
      {:else if imageError}
        <div class="p-4 bg-yellow-50 border border-yellow-200 rounded-md">
          <p class="text-sm text-yellow-800">{imageError}</p>
          <p class="text-xs text-yellow-600 mt-1 font-mono">{question.imageReference}</p>
        </div>
      {/if}
    </div>
  {/if}
</div>
