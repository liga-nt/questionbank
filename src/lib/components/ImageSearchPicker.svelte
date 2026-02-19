<script>
  import { createEventDispatcher } from 'svelte';
  import { db, functions } from '$lib/firebase/client';
  import { collection, getDocs, query, where } from 'firebase/firestore';
  import { getStorage, ref, getDownloadURL } from 'firebase/storage';
  import { httpsCallable } from 'firebase/functions';

  export let open = false;

  const dispatch = createEventDispatcher();

  let activeSource = 'saved';
  let searchQuery = '';
  let results = [];
  let loading = false;
  let error = null;
  let pagination = null;
  let currentPage = 1;
  let allSpecimenDocs = [];
  let savedImagesDocs = [];
  let selectedImage = null;
  let attaching = false;

  // Reset state when modal closes so it reloads fresh on next open.
  // Load default tab when it reopens.  Both bodies are in plain functions
  // so Svelte doesn't treat the assigned variables as reactive deps.
  $: if (!open) { doReset(); }
  $: if (open)  { doInitialLoad(); }

  function doReset() {
    results = [];
    selectedImage = null;
    searchQuery = '';
    error = null;
    pagination = null;
    currentPage = 1;
    allSpecimenDocs = [];
    savedImagesDocs = [];
  }

  function doInitialLoad() {
    if (results.length === 0 && !loading && activeSource === 'saved') {
      loadSavedImages(1);
    }
  }

  function switchSource(src) {
    activeSource = src;
    results = [];
    pagination = null;
    error = null;
    searchQuery = '';
    selectedImage = null;
    currentPage = 1;
    allSpecimenDocs = [];
    savedImagesDocs = [];
    if (src === 'saved') loadSavedImages(1);
  }

  // ---- PubMed Central (via SvelteKit API route) ----
  async function searchPubMed(page = 1) {
    if (!searchQuery.trim()) { error = 'Please enter a search term'; return; }
    loading = true;
    error = null;
    currentPage = page;
    try {
      const response = await fetch(`/api/images?query=${encodeURIComponent(searchQuery)}&page=${page}&perPage=20`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.details || data.error || 'Failed to fetch');
      results = data.results || [];
      pagination = data.pagination;
      if (results.length === 0) error = `No results for "${searchQuery}"`;
    } catch (err) {
      error = err.message;
      results = [];
    } finally {
      loading = false;
    }
  }

  // ---- Ed Uthman specimen library ----
  async function searchSpecimens(page = 1) {
    if (!searchQuery.trim()) { error = 'Please enter a search term'; return; }
    loading = true;
    error = null;
    currentPage = page;
    try {
      if (page === 1) {
        const words = searchQuery.trim().toLowerCase().split(/\s+/);
        const q = query(
          collection(db, 'specimenImages'),
          where('searchTokens', 'array-contains', words[0])
        );
        const snapshot = await getDocs(q);
        allSpecimenDocs = snapshot.docs.map(d => d.data());
        if (words.length > 1) {
          const rest = words.slice(1);
          allSpecimenDocs = allSpecimenDocs.filter(d =>
            rest.every(w => d.searchTokens.includes(w))
          );
        }
        if (allSpecimenDocs.length === 0) {
          error = `No specimen results for "${searchQuery}"`;
          results = [];
          pagination = null;
          return;
        }
      }
      const perPage = 20;
      const start = (page - 1) * perPage;
      const pageDocs = allSpecimenDocs.slice(start, start + perPage);
      const storage = getStorage();
      results = await Promise.all(pageDocs.map(async (d) => {
        try {
          const url = await getDownloadURL(ref(storage, d.storagePath));
          return { ...d, imageUrl: url };
        } catch { return { ...d, imageUrl: null }; }
      }));
      pagination = {
        page, perPage, total: allSpecimenDocs.length,
        totalPages: Math.ceil(allSpecimenDocs.length / perPage),
        showing: { from: start + 1, to: Math.min(start + perPage, allSpecimenDocs.length) }
      };
    } catch (err) {
      error = err.message;
      results = [];
    } finally {
      loading = false;
    }
  }

  // ---- Previously saved images ----
  async function loadSavedImages(page = 1) {
    loading = true;
    error = null;
    currentPage = page;
    try {
      if (page === 1) {
        const snapshot = await getDocs(collection(db, 'savedImages'));
        savedImagesDocs = snapshot.docs.map(d => ({ id: d.id, ...d.data() }));
        if (searchQuery.trim()) {
          const q = searchQuery.trim().toLowerCase();
          savedImagesDocs = savedImagesDocs.filter(d =>
            d.title.toLowerCase().includes(q) ||
            (d.tags || []).some(t => t.toLowerCase().includes(q))
          );
        }
      }
      const perPage = 20;
      const start = (page - 1) * perPage;
      const pageDocs = savedImagesDocs.slice(start, start + perPage);
      const storage = getStorage();
      results = await Promise.all(pageDocs.map(async (d) => {
        try {
          const url = await getDownloadURL(ref(storage, d.storagePath));
          return { ...d, imageUrl: url };
        } catch { return { ...d, imageUrl: null }; }
      }));
      pagination = {
        page, perPage, total: savedImagesDocs.length,
        totalPages: Math.ceil(savedImagesDocs.length / perPage),
        showing: { from: start + 1, to: Math.min(start + perPage, savedImagesDocs.length) }
      };
      if (results.length === 0 && !searchQuery.trim()) {
        error = 'No saved images yet.';
      } else if (results.length === 0) {
        error = `No saved images match "${searchQuery}"`;
      }
    } catch (err) {
      error = err.message;
      results = [];
    } finally {
      loading = false;
    }
  }

  function handleSearch(e) {
    e.preventDefault();
    selectedImage = null;
    if (activeSource === 'saved')     loadSavedImages(1);
    else if (activeSource === 'specimens') searchSpecimens(1);
    else                               searchPubMed(1);
  }

  function paginate(direction) {
    const newPage = currentPage + direction;
    if (activeSource === 'saved')     loadSavedImages(newPage);
    else if (activeSource === 'specimens') searchSpecimens(newPage);
    else                               searchPubMed(newPage);
  }

  // ---- Attach selected image to the generated question ----
  // PubMed images are downloaded to Storage first via the saveImage cloud function.
  // Specimens and saved images already live in Storage.
  async function attachSelected() {
    if (!selectedImage) return;
    attaching = true;
    try {
      let storagePath, imageUrl;
      if (activeSource === 'pubmed') {
        const bestUrl = selectedImage.image?.large || selectedImage.image?.grid150;
        if (!bestUrl) throw new Error('No image URL available');
        const save = httpsCallable(functions, 'saveImage');
        const result = await save({
          imageUrl: bestUrl,
          title: selectedImage.title || 'Untitled',
          description: selectedImage.image?.caption || '',
          tags: [...(selectedImage.mesh?.major || []), ...(selectedImage.mesh?.minor || []).slice(0, 3)],
          source: 'pubmed'
        });
        storagePath = result.data.storagePath;
        const storage = getStorage();
        imageUrl = await getDownloadURL(ref(storage, storagePath));
      } else {
        // specimens & saved both already have storagePath + imageUrl
        storagePath = selectedImage.storagePath;
        imageUrl = selectedImage.imageUrl;
      }
      dispatch('select', { storagePath, imageUrl });
    } catch (err) {
      console.error('Error attaching image:', err);
      alert('Failed to attach image.');
    } finally {
      attaching = false;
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
    class="bg-white rounded-lg w-full max-w-4xl max-h-[85vh] flex flex-col"
    on:click|stopPropagation
    on:keydown|stopPropagation
  >
    <!-- Header -->
    <div class="flex justify-between items-center px-6 py-4 border-b border-gray-200">
      <h2 class="text-lg font-bold text-gray-900">Search & Attach Image</h2>
      <button
        on:click={() => dispatch('close')}
        class="text-gray-500 hover:text-gray-700 text-2xl"
      >&times;</button>
    </div>

    <!-- Source tabs -->
    <div class="flex gap-1 px-6 pt-3 pb-1">
      <button
        on:click={() => switchSource('saved')}
        class="px-3 py-1.5 rounded-md text-sm font-medium transition-colors {activeSource === 'saved' ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-100'}"
      >Saved Images</button>
      <button
        on:click={() => switchSource('pubmed')}
        class="px-3 py-1.5 rounded-md text-sm font-medium transition-colors {activeSource === 'pubmed' ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-100'}"
      >PubMed Central</button>
      <button
        on:click={() => switchSource('specimens')}
        class="px-3 py-1.5 rounded-md text-sm font-medium transition-colors {activeSource === 'specimens' ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-100'}"
      >Ed Uthman</button>
    </div>

    <!-- Search bar -->
    <form on:submit={handleSearch} class="px-6 py-2 flex gap-2">
      <input
        type="text"
        bind:value={searchQuery}
        placeholder={activeSource === 'saved' ? 'Filter saved images...' : 'Search for images...'}
        class="flex-1 px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
      />
      <button
        type="submit"
        disabled={loading}
        class="bg-blue-600 text-white px-4 py-2 rounded-md text-sm hover:bg-blue-700 disabled:opacity-50"
      >
        {loading ? '...' : 'Search'}
      </button>
    </form>

    {#if error}
      <p class="px-6 text-red-600 text-sm pb-1">{error}</p>
    {/if}

    <!-- Scrollable body: detail preview OR results grid -->
    <div class="overflow-y-auto flex-1 px-6 pb-6">

      {#if selectedImage}
        <!-- ── Detail / attach panel ── -->
        <button
          on:click={() => { selectedImage = null; }}
          class="text-sm text-blue-600 hover:text-blue-800 mb-3"
        >← Back to results</button>

        <div class="bg-gray-50 rounded-lg p-4 flex items-center justify-center mb-4" style="max-height: 280px;">
          {#if activeSource === 'pubmed'}
            {#if selectedImage.image?.large}
              <img src={selectedImage.image.large} alt={selectedImage.title} class="max-w-full object-contain" style="max-height: 240px;" />
            {:else}
              <span class="text-gray-400 text-sm">No preview</span>
            {/if}
          {:else if selectedImage.imageUrl}
            <img src={selectedImage.imageUrl} alt={selectedImage.title} class="max-w-full object-contain" style="max-height: 240px;" />
          {:else}
            <span class="text-gray-400 text-sm">No preview</span>
          {/if}
        </div>

        <h3 class="font-semibold text-gray-900 mb-1">{selectedImage.title}</h3>
        {#if activeSource === 'pubmed'}
          {#if selectedImage.authors}
            <p class="text-xs text-gray-500">{selectedImage.authors}</p>
          {/if}
          {#if selectedImage.image?.caption}
            <p class="text-xs text-gray-600 mt-1">{selectedImage.image.caption}</p>
          {/if}
        {:else if selectedImage.tags?.length}
          <div class="flex flex-wrap gap-1 mt-1">
            {#each selectedImage.tags.slice(0, 4) as tag}
              <span class="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded">{tag}</span>
            {/each}
          </div>
        {/if}

        <div class="flex justify-end mt-4 pt-3 border-t border-gray-200">
          <button
            on:click={attachSelected}
            disabled={attaching}
            class="px-5 py-2 rounded-md font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50"
          >
            {attaching ? 'Attaching...' : 'Attach to Question'}
          </button>
        </div>

      {:else if loading}
        <div class="flex justify-center py-10">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>

      {:else if results.length === 0}
        <p class="text-center text-gray-500 py-8 text-sm">
          {activeSource === 'saved'
            ? 'No saved images yet. Try PubMed or Ed Uthman above.'
            : 'Enter a search term to find images.'}
        </p>

      {:else}
        <!-- ── Results grid ── -->
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
          {#each results as image}
            <button
              on:click={() => { selectedImage = image; }}
              class="border border-gray-200 rounded-lg overflow-hidden hover:ring-2 hover:ring-blue-500 transition-all text-left focus:outline-none"
            >
              <div class="aspect-square bg-gray-100 flex items-center justify-center">
                {#if activeSource === 'pubmed'}
                  {#if image.image?.grid150}
                    <img src={image.image.grid150} alt={image.title} class="w-full h-full object-contain" />
                  {:else}
                    <span class="text-gray-400 text-xs">No image</span>
                  {/if}
                {:else if image.imageUrl}
                  <img src={image.imageUrl} alt={image.title} class="w-full h-full object-contain" />
                {:else}
                  <span class="text-gray-400 text-xs">No image</span>
                {/if}
              </div>
              <div class="p-2">
                <p class="text-xs font-medium truncate">{image.title}</p>
              </div>
            </button>
          {/each}
        </div>

        <!-- Pagination -->
        {#if pagination && pagination.totalPages > 1}
          <div class="flex justify-center items-center gap-2 mt-4">
            <button
              on:click={() => paginate(-1)}
              disabled={currentPage === 1 || loading}
              class="px-3 py-1 border border-gray-300 rounded text-sm hover:bg-gray-50 disabled:opacity-50"
            >Prev</button>
            <span class="text-sm text-gray-600">Page {currentPage} of {pagination.totalPages}</span>
            <button
              on:click={() => paginate(1)}
              disabled={currentPage >= pagination.totalPages || loading}
              class="px-3 py-1 border border-gray-300 rounded text-sm hover:bg-gray-50 disabled:opacity-50"
            >Next</button>
          </div>
        {/if}
      {/if}
    </div>
  </div>
</div>
{/if}
