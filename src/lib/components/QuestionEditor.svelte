<script>
  import { onMount } from 'svelte';
  import { db } from '$lib/firebase/client';
  import { doc, updateDoc, serverTimestamp } from 'firebase/firestore';
  import { getStorage, ref, getDownloadURL } from 'firebase/storage';
  import { session } from '$lib/stores/session';
  import ImageSearchPicker from '$lib/components/ImageSearchPicker.svelte';

  export let question;

  // Local editable copies
  let questionText = question.questionText;
  let options = question.options.map(o => ({ ...o }));
  let correctAnswer = question.correctAnswer;

  let saving = false;
  let saved = false;
  let reviewStatus = question.reviewStatus || 'pending';

  // Approved questions are read-only
  $: locked = reviewStatus === 'approved';

  // Image attach state
  let showImagePicker = false;
  let attachedImageUrl = null;

  onMount(async () => {
    if (question.hasImage && question.imageReference) {
      await loadAttachedImage();
    }
  });

  async function loadAttachedImage() {
    try {
      const storage = getStorage();
      const storagePath = question.imageReference.includes('/')
        ? question.imageReference
        : `questions/images/${question.imageReference}`;
      attachedImageUrl = await getDownloadURL(ref(storage, storagePath));
    } catch (err) {
      console.error('Error loading attached image:', err);
    }
  }

  async function attachImage(event) {
    const image = event.detail;
    showImagePicker = false;
    try {
      await updateDoc(doc(db, 'generatedQuestions', question.id), {
        hasImage: true,
        imageReference: image.storagePath,
        updatedAt: serverTimestamp()
      });
      attachedImageUrl = image.imageUrl;
    } catch (err) {
      console.error('Error attaching image:', err);
      alert('Failed to attach image.');
    }
  }

  const letters = ['A', 'B', 'C', 'D', 'E'];

  function addOption() {
    if (options.length >= 5) return;
    const nextLetter = letters[options.length];
    options = [...options, { letter: nextLetter, text: '' }];
  }

  function removeOption(index) {
    if (options.length <= 2) return;
    options = options.filter((_, i) => i !== index);
    options = options.map((o, i) => ({ ...o, letter: letters[i] }));
    if (correctAnswer === options[options.length]?.letter) {
      correctAnswer = options[0].letter;
    }
  }

  async function saveEdits() {
    saving = true;
    saved = false;
    try {
      await updateDoc(doc(db, 'generatedQuestions', question.id), {
        questionText,
        options,
        correctAnswer,
        updatedAt: serverTimestamp()
      });
      saved = true;
      setTimeout(() => { saved = false; }, 2000);
    } catch (error) {
      console.error('Error saving edits:', error);
      alert('Failed to save edits.');
    } finally {
      saving = false;
    }
  }

  async function setReviewStatus(status) {
    saving = true;
    try {
      await updateDoc(doc(db, 'generatedQuestions', question.id), {
        questionText,
        options,
        correctAnswer,
        reviewStatus: status,
        reviewedBy: $session.user?.email || 'unknown',
        reviewedAt: serverTimestamp()
      });
      reviewStatus = status;
    } catch (error) {
      console.error('Error updating review status:', error);
      alert('Failed to update review status.');
    } finally {
      saving = false;
    }
  }
</script>

<div class="bg-white shadow-md rounded-lg p-6">
  <div class="flex items-center justify-between mb-4">
    <h2 class="text-lg font-semibold text-gray-900">Generated Question</h2>
    <div class="flex items-center space-x-2">
      {#if reviewStatus === 'approved'}
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
          ✓ Approved
        </span>
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-600">
          Locked
        </span>
      {:else if reviewStatus === 'rejected'}
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
          ✗ Rejected
        </span>
      {:else}
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
          Pending Review
        </span>
      {/if}
    </div>
  </div>

  <!-- Image descriptor + attach -->
  {#if question.imageDescriptor}
    <div class="mb-2 p-3 bg-blue-50 border border-blue-200 rounded-md">
      <p class="text-xs font-semibold text-blue-700 uppercase tracking-wide mb-1">Image Needed</p>
      <p class="text-sm text-blue-800">{question.imageDescriptor}</p>
    </div>

    {#if attachedImageUrl}
      <div class="mb-4">
        <div class="rounded-md overflow-hidden border border-gray-200">
          <img src={attachedImageUrl} alt="Attached image" class="max-w-full h-auto max-h-48 object-contain" />
        </div>
        {#if !locked}
          <button
            on:click={() => { showImagePicker = true; }}
            class="mt-2 text-sm text-blue-600 hover:text-blue-800"
          >
            Change image
          </button>
        {/if}
      </div>
    {:else if !locked}
      <div class="mb-4">
        <button
          on:click={() => { showImagePicker = true; }}
          class="px-4 py-2 border border-blue-300 text-blue-700 rounded-md hover:bg-blue-50 text-sm font-medium"
        >
          Search & Attach Image
        </button>
      </div>
    {/if}
  {/if}

  <!-- Question Text -->
  <div class="mb-4">
    <label class="block text-sm font-medium text-gray-700 mb-1">Clinical Vignette</label>
    <textarea
      bind:value={questionText}
      rows="6"
      disabled={locked}
      class="w-full p-3 border border-gray-300 rounded-md text-gray-800 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-y {locked ? 'bg-gray-50 cursor-not-allowed' : ''}"
    />
  </div>

  <!-- Options -->
  <div class="mb-4">
    <label class="block text-sm font-medium text-gray-700 mb-2">Answer Options</label>
    <div class="space-y-2">
      {#each options as option, index}
        <div class="flex items-center space-x-2">
          <input
            type="radio"
            name="correctAnswer"
            value={option.letter}
            checked={correctAnswer === option.letter}
            disabled={locked}
            on:change={() => { correctAnswer = option.letter; }}
            class="h-4 w-4 text-green-600"
          />
          <span
            class="inline-flex items-center justify-center w-7 h-7 rounded-full text-sm font-bold flex-shrink-0 {correctAnswer === option.letter
              ? 'bg-green-500 text-white'
              : 'bg-gray-200 text-gray-700'}"
          >
            {option.letter}
          </span>
          <input
            type="text"
            bind:value={option.text}
            placeholder="Option {option.letter} text..."
            disabled={locked}
            class="flex-1 p-2 border border-gray-300 rounded-md text-gray-800 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 {locked ? 'bg-gray-50 cursor-not-allowed' : ''}"
          />
          {#if !locked}
            <button
              on:click={() => removeOption(index)}
              disabled={options.length <= 2}
              class="text-gray-400 hover:text-red-500 disabled:opacity-30 disabled:cursor-not-allowed px-1"
              title="Remove option"
            >
              ✕
            </button>
          {/if}
        </div>
      {/each}
    </div>
    {#if !locked}
      {#if options.length < 5}
        <button
          on:click={addOption}
          class="mt-2 text-sm text-blue-600 hover:text-blue-800"
        >
          + Add option
        </button>
      {/if}
      <p class="mt-1 text-xs text-gray-500">Select the radio button next to the correct answer</p>
    {/if}
  </div>

  <!-- Action Buttons -->
  <div class="flex items-center space-x-3 pt-4 border-t">
    {#if locked}
      <!-- Approved & locked: only Unapprove available -->
      <div class="flex-1"></div>
      <button
        on:click={() => setReviewStatus('pending')}
        disabled={saving}
        class="px-5 py-2 rounded-md font-medium text-sm bg-amber-500 text-white hover:bg-amber-600 disabled:opacity-50"
      >
        Unapprove
      </button>
    {:else}
      <!-- Pending or Rejected: full edit controls -->
      <button
        on:click={saveEdits}
        disabled={saving}
        class="px-4 py-2 rounded-md font-medium text-sm bg-gray-100 text-gray-700 hover:bg-gray-200 disabled:opacity-50"
      >
        {saved ? '✓ Saved' : saving ? 'Saving...' : 'Save Edits'}
      </button>

      <div class="flex-1"></div>

      <button
        on:click={() => setReviewStatus('approved')}
        disabled={saving}
        class="px-5 py-2 rounded-md font-medium text-sm bg-green-500 text-white hover:bg-green-600 disabled:opacity-50"
      >
        Approve
      </button>
      <button
        on:click={() => setReviewStatus('rejected')}
        disabled={saving || reviewStatus === 'rejected'}
        class="px-5 py-2 rounded-md font-medium text-sm transition-colors {reviewStatus === 'rejected'
          ? 'bg-red-600 text-white cursor-default'
          : 'bg-red-500 text-white hover:bg-red-600 disabled:opacity-50'}"
      >
        {reviewStatus === 'rejected' ? '✗ Rejected' : 'Reject'}
      </button>
    {/if}
  </div>
</div>

<ImageSearchPicker open={showImagePicker} on:select={attachImage} on:close={() => { showImagePicker = false; }} />
