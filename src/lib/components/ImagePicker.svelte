<script>
  import { createEventDispatcher } from 'svelte';
  import { db } from '$lib/firebase/client';
  import { collection, getDocs } from 'firebase/firestore';
  import { getStorage, ref, getDownloadURL } from 'firebase/storage';

  export let open = false;

  const dispatch = createEventDispatcher();

  let savedImages = [];
  let loading = false;
  let searchQuery = '';
  let filteredImages = [];

  // Reload every time the picker is opened
  $: if (open) loadImages();

  $: filteredImages = searchQuery.trim()
    ? savedImages.filter(img =>
        img.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (img.tags || []).some(t => t.toLowerCase().includes(searchQuery.toLowerCase()))
      )
    : savedImages;

  async function loadImages() {
    if (loading) return;
    loading = true;
    searchQuery = '';
    try {
      const snapshot = await getDocs(collection(db, 'savedImages'));
      const docs = snapshot.docs.map(d => ({ id: d.id, ...d.data() }));

      const storage = getStorage();
      savedImages = await Promise.all(docs.map(async (d) => {
        try {
          const url = await getDownloadURL(ref(storage, d.storagePath));
          return { ...d, imageUrl: url };
        } catch {
          return { ...d, imageUrl: null };
        }
      }));
    } catch (err) {
      console.error('Error loading saved images for picker:', err);
    } finally {
      loading = false;
    }
  }
</script>

{#if open}
<div
  class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
  on:click={() => dispatch('close')}
  on:keydown={(e) => e.key === 'Escape' && dispatch('close')}
  role="dialog"
  tabindex="0"
>
  <div
    class="bg-white rounded-lg w-full max-w-3xl max-h-[85vh] flex flex-col"
    on:click|stopPropagation
    on:keydown|stopPropagation
  >
    <!-- Header -->
    <div class="flex justify-between items-center px-6 py-4 border-b border-gray-200">
      <h2 class="text-lg font-bold text-gray-900">Pick an Image</h2>
      <button
        on:click={() => dispatch('close')}
        class="text-gray-500 hover:text-gray-700 text-2xl"
      >&times;</button>
    </div>

    <!-- Search -->
    <div class="px-6 py-3 border-b border-gray-100">
      <input
        type="text"
        bind:value={searchQuery}
        placeholder="Search by title or tag..."
        class="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
        autofocus
      />
    </div>

    <!-- Grid -->
    <div class="p-6 overflow-y-auto flex-1">
      {#if loading}
        <div class="flex justify-center py-12">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      {:else if filteredImages.length === 0}
        <p class="text-center text-gray-500 py-8">
          {searchQuery ? 'No images match your search.' : 'No saved images yet. Save images from the Image Search page.'}
        </p>
      {:else}
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-4">
          {#each filteredImages as image}
            <button
              on:click={() => dispatch('select', image)}
              class="border border-gray-200 rounded-lg overflow-hidden hover:ring-2 hover:ring-blue-500 focus:ring-2 focus:ring-blue-500 transition-all text-left focus:outline-none"
            >
              <div class="aspect-square bg-gray-100 flex items-center justify-center">
                {#if image.imageUrl}
                  <img src={image.imageUrl} alt={image.title} class="w-full h-full object-contain" />
                {:else}
                  <span class="text-gray-400 text-sm">No image</span>
                {/if}
              </div>
              <div class="p-2">
                <p class="text-sm font-medium truncate">{image.title}</p>
                {#if image.tags && image.tags.length > 0}
                  <div class="flex flex-wrap gap-1 mt-1">
                    {#each image.tags.slice(0, 2) as tag}
                      <span class="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded">{tag}</span>
                    {/each}
                  </div>
                {/if}
              </div>
            </button>
          {/each}
        </div>
      {/if}
    </div>
  </div>
</div>
{/if}
