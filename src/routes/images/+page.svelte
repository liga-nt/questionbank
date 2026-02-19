<script>
	import { session } from '$lib/stores/session';
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';
	import { db, functions } from '$lib/firebase/client';
	import { collection, query, where, getDocs, doc, deleteDoc } from 'firebase/firestore';
	import { getStorage, ref, getDownloadURL, deleteObject } from 'firebase/storage';
	import { httpsCallable } from 'firebase/functions';

	let searchQuery = '';
	let results = [];
	let loading = false;
	let error = null;
	let pagination = null;
	let currentPage = 1;
	let selectedImage = null;
	let originalImageUrl = null;
	let loadingOriginal = false;
	let licenseFilter = ''; // '', 'by', 'bync', 'byncnd', 'byncsa'
	let imageTypeFilter = ''; // '', 'xg', 'xm', 'x', 'm', 'mc', 'ph', 'u', 'c', 'p', 'g'
	let specialtyFilter = ''; // specialty codes

	let activeSource = 'pubmed'; // 'pubmed' | 'specimens'
	let allSpecimenDocs = [];    // cached raw docs (no URLs) for client-side pagination

	let saving = false;
	let savedConfirmation = false;
	let savedImagesDocs = [];

	onMount(() => {
		if (!$session.loading && !$session.loggedIn) {
			localStorage.setItem('redirectUrl', '/images');
			goto('/login');
		}
	});

	async function searchImages(page = 1) {
		if (!searchQuery.trim()) {
			error = 'Please enter a search term';
			return;
		}

		loading = true;
		error = null;
		currentPage = page;

		try {
			const licenseParam = licenseFilter ? `&lic=${licenseFilter}` : '';
			const imageTypeParam = imageTypeFilter ? `&it=${imageTypeFilter}` : '';
			const specialtyParam = specialtyFilter ? `&sp=${specialtyFilter}` : '';
			const response = await fetch(`/api/images?query=${encodeURIComponent(searchQuery)}&page=${page}&perPage=20${licenseParam}${imageTypeParam}${specialtyParam}`);
			const data = await response.json();

			if (!response.ok) {
				console.error('API Error:', data);
				throw new Error(data.details || data.error || 'Failed to fetch images');
			}

			console.log('Received data:', data);
			results = data.results || [];
			pagination = data.pagination;

			if (results.length === 0) {
				error = `No results found for "${searchQuery}"`;
			}
		} catch (err) {
			console.error('Search error:', err);
			error = err.message;
			results = [];
		} finally {
			loading = false;
		}
	}

	function handleSearch(e) {
		e.preventDefault();
		if (activeSource === 'saved') {
			loadSavedImages(1);
		} else if (activeSource === 'specimens') {
			searchSpecimens(1);
		} else {
			searchImages(1);
		}
	}

	async function searchSpecimens(page = 1) {
		if (!searchQuery.trim()) {
			error = 'Please enter a search term';
			return;
		}

		loading = true;
		error = null;
		currentPage = page;

		try {
			if (page === 1) {
				// Fresh search: query Firestore on the first word
				const words = searchQuery.trim().toLowerCase().split(/\s+/);
				const q = query(
					collection(db, 'specimenImages'),
					where('searchTokens', 'array-contains', words[0])
				);
				const snapshot = await getDocs(q);
				allSpecimenDocs = snapshot.docs.map(doc => doc.data());

				// Multi-word: filter remaining words client-side
				if (words.length > 1) {
					const rest = words.slice(1);
					allSpecimenDocs = allSpecimenDocs.filter(doc =>
						rest.every(w => doc.searchTokens.includes(w))
					);
				}

				if (allSpecimenDocs.length === 0) {
					error = `No specimen results found for "${searchQuery}"`;
					results = [];
					pagination = null;
					return;
				}
			}

			// Paginate from cached docs
			const perPage = 20;
			const start   = (page - 1) * perPage;
			const pageDocs = allSpecimenDocs.slice(start, start + perPage);

			// Fetch download URLs only for this page
			const storage = getStorage();
			results = await Promise.all(pageDocs.map(async (doc) => {
				try {
					const url = await getDownloadURL(ref(storage, doc.storagePath));
					return { ...doc, imageUrl: url };
				} catch {
					return { ...doc, imageUrl: null };
				}
			}));

			pagination = {
				page,
				perPage,
				total: allSpecimenDocs.length,
				totalPages: Math.ceil(allSpecimenDocs.length / perPage),
				showing: {
					from: start + 1,
					to:   Math.min(start + perPage, allSpecimenDocs.length)
				}
			};
		} catch (err) {
			console.error('Specimen search error:', err);
			error = err.message;
			results = [];
		} finally {
			loading = false;
		}
	}

	async function fetchOriginalImage(pmcid, imageId) {
		if (!pmcid) return null;

		loadingOriginal = true;
		try {
			const url = `/api/image-original?pmcid=${encodeURIComponent(pmcid)}&imageId=${encodeURIComponent(imageId || '')}`;
			console.log('Fetching original image from:', url);
			const response = await fetch(url);
			console.log('Response status:', response.status);
			console.log('Response headers:', response.headers.get('content-type'));

			const text = await response.text();
			console.log('Response body:', text.substring(0, 500));

			let data;
			try {
				data = JSON.parse(text);
			} catch (parseErr) {
				console.error('Failed to parse JSON:', parseErr);
				console.error('Response was:', text);
				return null;
			}

			if (response.ok && data.originalUrl) {
				console.log('Found original URL:', data.originalUrl);
				return data.originalUrl;
			}
			console.log('No original URL found. Response:', data);
			return null;
		} catch (err) {
			console.error('Error fetching original image:', err);
			return null;
		} finally {
			loadingOriginal = false;
		}
	}

	async function openImageDetails(image) {
		selectedImage = image;
		originalImageUrl = null;
		savedConfirmation = false;

		// Specimens already have the full image; only fetch for PubMed
		if (activeSource === 'pubmed' && image.pmcid && image.image?.id) {
			originalImageUrl = await fetchOriginalImage(image.pmcid, image.image.id);
		}
	}

	function closeImageDetails() {
		selectedImage = null;
		originalImageUrl = null;
		savedConfirmation = false;
	}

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
						(d.tags || []).some(t => t.toLowerCase().includes(q)) ||
						(d.description || '').toLowerCase().includes(q)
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
				} catch {
					return { ...d, imageUrl: null };
				}
			}));

			pagination = {
				page,
				perPage,
				total: savedImagesDocs.length,
				totalPages: Math.ceil(savedImagesDocs.length / perPage),
				showing: {
					from: start + 1,
					to: Math.min(start + perPage, savedImagesDocs.length)
				}
			};

			if (results.length === 0 && !searchQuery.trim()) {
				error = 'No saved images yet. Save images from PubMed or Ed Uthman Library.';
			} else if (results.length === 0) {
				error = `No saved images match "${searchQuery}"`;
			}
		} catch (err) {
			console.error('Error loading saved images:', err);
			error = err.message;
			results = [];
		} finally {
			loading = false;
		}
	}

	async function saveImageForLater() {
		saving = true;
		savedConfirmation = false;

		try {
			const save = httpsCallable(functions, 'saveImage');

			if (activeSource === 'pubmed') {
				const bestUrl = originalImageUrl || selectedImage.image.large;
				if (!bestUrl) {
					alert('No image URL available to save.');
					return;
				}
				const tags = [
					...(selectedImage.mesh?.major || []),
					...(selectedImage.mesh?.minor || []).slice(0, 3)
				];
				await save({
					imageUrl: bestUrl,
					title: selectedImage.title || 'Untitled',
					description: selectedImage.image?.caption || '',
					tags,
					source: 'pubmed'
				});
			} else if (activeSource === 'specimens') {
				await save({
					specimenStoragePath: selectedImage.storagePath,
					title: selectedImage.title || 'Untitled',
					description: selectedImage.description || '',
					tags: selectedImage.tags || [],
					source: 'specimen'
				});
			}

			savedConfirmation = true;
			setTimeout(() => { savedConfirmation = false; }, 3000);
		} catch (err) {
			console.error('Error saving image:', err);
			alert('Failed to save image.');
		} finally {
			saving = false;
		}
	}

	async function removeSavedImage() {
		if (!confirm('Remove this image from your saved collection?')) return;
		try {
			await deleteDoc(doc(db, 'savedImages', selectedImage.id));
			if (selectedImage.storagePath && selectedImage.storagePath.startsWith('saved-images/')) {
				const storage = getStorage();
				await deleteObject(ref(storage, selectedImage.storagePath));
			}
			results = results.filter(r => r.id !== selectedImage.id);
			savedImagesDocs = savedImagesDocs.filter(d => d.id !== selectedImage.id);
			closeImageDetails();
		} catch (err) {
			console.error('Error removing saved image:', err);
			alert('Failed to remove image.');
		}
	}
</script>

<div class="container mx-auto px-4 py-8">
	{#if $session.loading}
		<div class="text-center">
			<p>Loading...</p>
		</div>
	{:else if !$session.loggedIn}
		<div class="text-center">
			<p>Please log in to access the image finder.</p>
		</div>
	{:else}
		<div class="max-w-7xl mx-auto">
			<h1 class="text-3xl font-bold mb-6">Biomedical Image Search</h1>

			<!-- Source Toggle -->
			<div class="flex gap-2 mb-4">
				<button
					on:click={() => { activeSource = 'pubmed'; results = []; pagination = null; error = null; }}
					class="px-4 py-2 rounded-lg font-medium transition-colors {activeSource === 'pubmed'
						? 'bg-blue-600 text-white'
						: 'border border-gray-300 text-gray-700 hover:bg-gray-50'}"
				>
					PubMed Central
				</button>
				<button
					on:click={() => { activeSource = 'specimens'; results = []; pagination = null; error = null; allSpecimenDocs = []; }}
					class="px-4 py-2 rounded-lg font-medium transition-colors {activeSource === 'specimens'
						? 'bg-blue-600 text-white'
						: 'border border-gray-300 text-gray-700 hover:bg-gray-50'}"
				>
					Ed Uthman Library
				</button>
				<button
					on:click={() => { activeSource = 'saved'; results = []; pagination = null; error = null; searchQuery = ''; loadSavedImages(1); }}
					class="px-4 py-2 rounded-lg font-medium transition-colors {activeSource === 'saved'
						? 'bg-blue-600 text-white'
						: 'border border-gray-300 text-gray-700 hover:bg-gray-50'}"
				>
					Saved Images
				</button>
			</div>

			<p class="text-gray-600 mb-6">
				{activeSource === 'pubmed'
					? 'Search over 3.7 million biomedical images from PubMed Central'
					: activeSource === 'specimens'
						? 'Search curated medical specimen photographs'
						: 'Images you\'ve saved for future use'}
			</p>

			<!-- Search Form -->
			<form on:submit={handleSearch} class="mb-8">
				<div class="flex gap-2 mb-3">
					<input
						type="text"
						bind:value={searchQuery}
						placeholder="Search for biomedical images (e.g., 'heart', 'brain MRI', 'cell structure')..."
						class="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
					/>
					<button
						type="submit"
						disabled={loading}
						class="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
					>
						{loading ? 'Searching...' : 'Search'}
					</button>
				</div>
				{#if activeSource === 'pubmed'}
			<div class="grid grid-cols-1 md:grid-cols-3 gap-3">
					<div class="flex flex-col gap-1">
						<label class="text-sm font-medium text-gray-700">Image Type:</label>
						<select
							bind:value={imageTypeFilter}
							on:change={() => searchQuery && searchImages(1)}
							class="text-sm px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
						>
							<option value="">All Types</option>
							<option value="xg">Exclude Graphics/Charts</option>
							<option value="xm">Exclude Multipanel</option>
							<optgroup label="Specific Types">
								<option value="x">X-ray</option>
								<option value="m">MRI</option>
								<option value="c">CT Scan</option>
								<option value="u">Ultrasound</option>
								<option value="mc">Microscopy</option>
								<option value="ph">Photographs</option>
								<option value="p">PET Scan</option>
								<option value="g">Graphics/Charts Only</option>
							</optgroup>
						</select>
					</div>
					<div class="flex flex-col gap-1">
						<label class="text-sm font-medium text-gray-700">Specialty:</label>
						<select
							bind:value={specialtyFilter}
							on:change={() => searchQuery && searchImages(1)}
							class="text-sm px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
						>
							<option value="">All Specialties</option>
							<option value="b">Behavioral Sciences</option>
							<option value="bc">Biochemistry</option>
							<option value="c">Cancer</option>
							<option value="ca">Cardiology</option>
							<option value="cc">Critical Care</option>
							<option value="d">Dentistry</option>
							<option value="de">Dermatology</option>
							<option value="dt">Drug Therapy</option>
							<option value="e">Emergency Medicine</option>
							<option value="en">Endocrinology</option>
							<option value="eh">Environmental Health</option>
							<option value="f">Family Practice</option>
							<option value="g">Gastroenterology</option>
							<option value="ge">Genetics</option>
							<option value="gr">Geriatrics</option>
							<option value="gy">Gynecology and Obstetrics</option>
							<option value="h">Hematology</option>
							<option value="id">Infectious Diseases</option>
							<option value="im">Internal Medicine</option>
							<option value="n">Nephrology</option>
							<option value="ne">Neurology</option>
							<option value="nu">Nursing</option>
							<option value="o">Ophthalmology</option>
							<option value="or">Orthopedics</option>
							<option value="ot">Otolaryngology</option>
							<option value="p">Pediatrics</option>
							<option value="py">Psychiatry</option>
							<option value="pu">Pulmonary Diseases</option>
							<option value="r">Rheumatology</option>
							<option value="s">Surgery</option>
							<option value="t">Toxicology</option>
							<option value="u">Urology</option>
							<option value="v">Vascular Diseases</option>
							<option value="vi">Virology</option>
						</select>
					</div>
					<div class="flex flex-col gap-1">
						<label class="text-sm font-medium text-gray-700">License:</label>
						<select
							bind:value={licenseFilter}
							on:change={() => searchQuery && searchImages(1)}
							class="text-sm px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
						>
							<option value="">All Licenses</option>
							<option value="by">CC BY (Commercial use allowed)</option>
							<option value="bync">CC BY-NC (Non-commercial only)</option>
							<option value="byncnd">CC BY-NC-ND (Non-commercial, no derivatives)</option>
							<option value="byncsa">CC BY-NC-SA (Non-commercial, share-alike)</option>
						</select>
					</div>
				</div>
			{/if}
			</form>

			<!-- Error Message -->
			{#if error}
				<div class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
					{error}
				</div>
			{/if}

			<!-- Pagination Info -->
			{#if pagination && results.length > 0}
				<div class="mb-4 text-gray-600">
					Showing {pagination.showing.from} - {pagination.showing.to} of {pagination.total.toLocaleString()} results
				</div>
			{/if}

			<!-- Results Grid -->
			{#if results.length > 0}
				<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6 mb-8">
					{#each results as image}
						<div
							class="bg-white border border-gray-200 rounded-lg overflow-hidden shadow hover:shadow-lg transition-shadow cursor-pointer"
							on:click={() => openImageDetails(image)}
							on:keydown={(e) => e.key === 'Enter' && openImageDetails(image)}
							role="button"
							tabindex="0"
						>
							<div class="aspect-square bg-gray-100 flex items-center justify-center">
								{#if activeSource === 'specimens' || activeSource === 'saved'}
									{#if image.imageUrl}
										<img src={image.imageUrl} alt={image.title} class="w-full h-full object-contain" />
									{:else}
										<div class="text-gray-400">No image available</div>
									{/if}
								{:else if image.image.grid150}
									<img
										src={image.image.grid150}
										alt={image.title}
										class="w-full h-full object-contain"
									/>
								{:else}
									<div class="text-gray-400">No image available</div>
								{/if}
							</div>
							<div class="p-4">
								<h3 class="font-semibold text-sm mb-2 line-clamp-2">{image.title}</h3>
								{#if activeSource === 'saved'}
									{#if image.tags && image.tags.length > 0}
										<div class="flex flex-wrap gap-1">
											{#each image.tags.slice(0, 3) as tag}
												<span class="text-xs bg-blue-100 text-blue-800 px-2 py-0.5 rounded">{tag}</span>
											{/each}
										</div>
									{/if}
									<div class="mt-2">
										<span class="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded">
											{image.source === 'pubmed' ? 'PubMed' : 'Specimen'}
										</span>
									</div>
								{:else if activeSource === 'specimens'}
									{#if image.tags && image.tags.length > 0}
										<div class="flex flex-wrap gap-1">
											{#each image.tags.slice(0, 3) as tag}
												<span class="text-xs bg-blue-100 text-blue-800 px-2 py-0.5 rounded">{tag}</span>
											{/each}
										</div>
									{/if}
								{:else}
									{#if image.authors}
										<p class="text-xs text-gray-600 mb-1 line-clamp-1">{image.authors}</p>
									{/if}
									{#if image.journal.title}
										<p class="text-xs text-gray-500 line-clamp-1 mb-2">{image.journal.title}</p>
									{/if}
									<div class="flex items-center gap-1 mt-2">
										{#if image.docSource}
											<span class="text-xs bg-green-100 text-green-800 px-2 py-0.5 rounded">
												{image.docSource} Open Access
											</span>
										{/if}
										{#if licenseFilter}
											<span class="text-xs bg-blue-100 text-blue-800 px-2 py-0.5 rounded">
												{licenseFilter === 'by' ? 'CC BY' :
												 licenseFilter === 'bync' ? 'CC BY-NC' :
												 licenseFilter === 'byncnd' ? 'CC BY-NC-ND' :
												 licenseFilter === 'byncsa' ? 'CC BY-NC-SA' : ''}
											</span>
										{/if}
									</div>
								{/if}
							</div>
						</div>
					{/each}
				</div>

				<!-- Pagination Controls -->
				{#if pagination && pagination.totalPages > 1}
					<div class="flex justify-center gap-2 mb-8">
						<button
							on:click={() => activeSource === 'saved' ? loadSavedImages(currentPage - 1) : activeSource === 'specimens' ? searchSpecimens(currentPage - 1) : searchImages(currentPage - 1)}
							disabled={currentPage === 1 || loading}
							class="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
						>
							Previous
						</button>

						<span class="px-4 py-2">
							Page {currentPage} of {pagination.totalPages}
						</span>

						<button
							on:click={() => activeSource === 'saved' ? loadSavedImages(currentPage + 1) : activeSource === 'specimens' ? searchSpecimens(currentPage + 1) : searchImages(currentPage + 1)}
							disabled={currentPage >= pagination.totalPages || loading}
							class="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
						>
							Next
						</button>
					</div>
				{/if}
			{:else if !loading && searchQuery}
				<div class="text-center text-gray-500 py-12">
					No results found for "{searchQuery}"
				</div>
			{/if}
		</div>
	{/if}
</div>

<!-- Image Details Modal -->
{#if selectedImage}
	<div
		class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
		on:click={closeImageDetails}
		on:keydown={(e) => e.key === 'Escape' && closeImageDetails()}
		role="button"
		tabindex="0"
	>
		<div
			class="bg-white rounded-lg max-w-4xl max-h-[90vh] overflow-y-auto"
			on:click|stopPropagation
			on:keydown|stopPropagation
			role="dialog"
			tabindex="0"
		>
			<div class="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex justify-between items-center">
				<h2 class="text-xl font-bold">Image Details</h2>
				<button
					on:click={closeImageDetails}
					class="text-gray-500 hover:text-gray-700 text-2xl"
				>
					&times;
				</button>
			</div>

			<div class="p-6">
				{#if activeSource === 'saved'}
					{#if selectedImage.imageUrl}
						<div class="mb-6 bg-gray-100 rounded-lg p-4 flex items-center justify-center">
							<img src={selectedImage.imageUrl} alt={selectedImage.title} class="max-w-full max-h-96 object-contain" />
						</div>
					{/if}

					<h3 class="text-2xl font-bold mb-3">{selectedImage.title}</h3>

					<div class="mb-3">
						<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium {selectedImage.source === 'pubmed' ? 'bg-green-100 text-green-800' : 'bg-purple-100 text-purple-800'}">
							{selectedImage.source === 'pubmed' ? 'PubMed Central' : 'Ed Uthman Library'}
						</span>
					</div>

					{#if selectedImage.tags && selectedImage.tags.length > 0}
						<div class="mb-4">
							<span class="font-semibold">Tags:</span>
							<div class="flex flex-wrap gap-1 mt-2">
								{#each selectedImage.tags as tag}
									<span class="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">{tag}</span>
								{/each}
							</div>
						</div>
					{/if}

					{#if selectedImage.description}
						<div class="mb-4">
							<span class="font-semibold">Description:</span>
							<p class="mt-1 text-gray-700 whitespace-pre-wrap">{selectedImage.description}</p>
						</div>
					{/if}

					<div class="flex flex-wrap gap-3 pt-4 border-t border-gray-200">
						{#if selectedImage.imageUrl}
							<a
								href={selectedImage.imageUrl}
								download
								target="_blank"
								rel="noopener noreferrer"
								class="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700 flex items-center gap-2"
							>
								Download
							</a>
						{/if}
						<button
							on:click={removeSavedImage}
							class="border border-red-300 text-red-600 px-4 py-2 rounded-lg hover:bg-red-50"
						>
							Remove from Saved
						</button>
					</div>

				{:else if activeSource === 'specimens'}
					{#if selectedImage.imageUrl}
						<div class="mb-6 bg-gray-100 rounded-lg p-4 flex items-center justify-center">
							<img src={selectedImage.imageUrl} alt={selectedImage.title} class="max-w-full max-h-96 object-contain" />
						</div>
					{/if}

					<h3 class="text-2xl font-bold mb-3">{selectedImage.title}</h3>

					{#if selectedImage.tags && selectedImage.tags.length > 0}
						<div class="mb-4">
							<span class="font-semibold">Tags:</span>
							<div class="flex flex-wrap gap-1 mt-2">
								{#each selectedImage.tags as tag}
									<span class="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">{tag}</span>
								{/each}
							</div>
						</div>
					{/if}

					{#if selectedImage.description}
						<div class="mb-4">
							<span class="font-semibold">Description:</span>
							<p class="mt-1 text-gray-700 whitespace-pre-wrap">{selectedImage.description}</p>
						</div>
					{/if}

					<div class="flex flex-wrap gap-3 pt-4 border-t border-gray-200">
						{#if selectedImage.imageUrl}
							<a
								href={selectedImage.imageUrl}
								download
								target="_blank"
								rel="noopener noreferrer"
								class="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700 flex items-center gap-2"
							>
								<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path>
								</svg>
								Download Image
							</a>
						{/if}
						<a
							href="https://www.flickr.com/photos/euthman/{selectedImage.flickrId}/"
							target="_blank"
							rel="noopener noreferrer"
							class="border border-gray-300 px-4 py-2 rounded-lg hover:bg-gray-50"
						>
							View on Flickr
						</a>
						<button
							on:click={saveImageForLater}
							disabled={saving || savedConfirmation}
							class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 disabled:opacity-50"
						>
							{savedConfirmation ? '✓ Saved!' : saving ? 'Saving...' : 'Save for Later'}
						</button>
					</div>
				{:else}
				<!-- Large Image -->
				{#if loadingOriginal}
					<div class="mb-6 bg-gray-100 rounded-lg p-4 flex items-center justify-center h-96">
						<div class="text-center">
							<div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-2"></div>
							<p class="text-gray-600">Loading high-resolution image...</p>
						</div>
					</div>
				{:else if originalImageUrl}
					<div class="mb-6 bg-gray-100 rounded-lg p-4 flex items-center justify-center">
						<img
							src={originalImageUrl}
							alt={selectedImage.title}
							class="max-w-full max-h-96 object-contain"
						/>
					</div>
					<div class="mb-4 p-2 bg-green-50 border border-green-200 rounded text-sm text-green-800">
						✓ Showing original high-resolution image from PMC
					</div>
				{:else if selectedImage.image.large}
					<div class="mb-6 bg-gray-100 rounded-lg p-4 flex items-center justify-center">
						<img
							src={selectedImage.image.large}
							alt={selectedImage.title}
							class="max-w-full max-h-96 object-contain"
						/>
					</div>
					<div class="mb-4 p-2 bg-yellow-50 border border-yellow-200 rounded text-sm text-yellow-800">
						⚠ Showing 512px preview (original not available from Open-i API)
					</div>
				{/if}

				<!-- Title and Authors -->
				<h3 class="text-2xl font-bold mb-3">{selectedImage.title}</h3>

				{#if selectedImage.authors}
					<div class="mb-4">
						<span class="font-semibold">Authors:</span> {selectedImage.authors}
					</div>
				{/if}

				<!-- Journal Info -->
				{#if selectedImage.journal.title}
					<div class="mb-4">
						<span class="font-semibold">Journal:</span> {selectedImage.journal.title}
						{#if selectedImage.journal.date?.year}
							({selectedImage.journal.date.year})
						{/if}
					</div>
				{/if}

				<!-- Affiliation -->
				{#if selectedImage.affiliate}
					<div class="mb-4">
						<span class="font-semibold">Affiliation:</span> {selectedImage.affiliate}
					</div>
				{/if}

				<!-- License/Source -->
				{#if selectedImage.docSource}
					<div class="mb-4 bg-green-50 border border-green-200 rounded-lg p-3">
						<div class="flex items-center gap-2">
							<svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
							</svg>
							<div>
								<span class="font-semibold text-green-800">Open Access Image</span>
								<p class="text-sm text-green-700 mt-1">
									Source: {selectedImage.docSource} (PubMed Central Open Access)
									{#if licenseFilter}
										<br/>
										<span class="font-medium">
											License: {licenseFilter === 'by' ? 'CC BY - Commercial use allowed' :
													 licenseFilter === 'bync' ? 'CC BY-NC - Non-commercial only' :
													 licenseFilter === 'byncnd' ? 'CC BY-NC-ND - Non-commercial, no derivatives' :
													 licenseFilter === 'byncsa' ? 'CC BY-NC-SA - Non-commercial, share-alike' : ''}
										</span>
									{/if}
									<br/>
									<span class="text-xs">Free to use with proper attribution{licenseFilter && licenseFilter !== 'by' ? ' (non-commercial use only)' : ''}.</span>
								</p>
							</div>
						</div>
					</div>
				{/if}

				<!-- Image Caption -->
				{#if selectedImage.image.caption}
					<div class="mb-4">
						<span class="font-semibold">Image Caption:</span>
						<p class="mt-1 text-gray-700">{@html selectedImage.image.caption}</p>
					</div>
				{/if}

				<!-- Outcomes/Descriptions -->
				{#if selectedImage.outcomes && selectedImage.outcomes.length > 0}
					<div class="mb-4">
						<span class="font-semibold">Key Findings:</span>
						<ul class="mt-2 space-y-2">
							{#each selectedImage.outcomes as outcome}
								{#if outcome.text}
									<li class="text-gray-700 pl-4 border-l-2 border-blue-500">{outcome.text}</li>
								{/if}
							{/each}
						</ul>
					</div>
				{/if}

				<!-- MeSH Terms -->
				{#if selectedImage.mesh.major.length > 0 || selectedImage.mesh.minor.length > 0}
					<div class="mb-4">
						<span class="font-semibold">Medical Subject Headings (MeSH):</span>
						<div class="mt-2">
							{#if selectedImage.mesh.major.length > 0}
								<div class="mb-2">
									<span class="text-sm font-medium text-gray-600">Major topics:</span>
									<div class="flex flex-wrap gap-1 mt-1">
										{#each selectedImage.mesh.major as term}
											<span class="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">{term}</span>
										{/each}
									</div>
								</div>
							{/if}
							{#if selectedImage.mesh.minor.length > 0}
								<div>
									<span class="text-sm font-medium text-gray-600">Related topics:</span>
									<div class="flex flex-wrap gap-1 mt-1">
										{#each selectedImage.mesh.minor as term}
											<span class="bg-gray-100 text-gray-700 text-xs px-2 py-1 rounded">{term}</span>
										{/each}
									</div>
								</div>
							{/if}
						</div>
					</div>
				{/if}

				<!-- IDs -->
				<div class="mb-4 text-sm text-gray-600">
					{#if selectedImage.pmcid}
						<div>PMC ID: {selectedImage.pmcid}</div>
					{/if}
					{#if selectedImage.pmid}
						<div>PubMed ID: {selectedImage.pmid}</div>
					{/if}
					{#if selectedImage.image.id}
						<div>Image ID: {selectedImage.image.id}</div>
					{/if}
				</div>

				<!-- DEBUG: Image URLs -->
				<div class="mb-4 p-3 bg-yellow-50 border border-yellow-200 rounded text-xs">
					<div class="font-semibold mb-1">DEBUG - Available image URLs:</div>
					<div>thumb: {selectedImage.image.thumb || 'N/A'}</div>
					<div>large: {selectedImage.image.large || 'N/A'}</div>
					<div>thumbLarge: {selectedImage.image.thumbLarge || 'N/A'}</div>
					<div>grid150: {selectedImage.image.grid150 || 'N/A'}</div>
					<div>original (Open-i): {selectedImage.image.original || 'N/A'}</div>
					<div class="mt-2 pt-2 border-t border-yellow-300">
						<span class="font-semibold">PMC original (fetched):</span> {originalImageUrl || (loadingOriginal ? 'Loading...' : 'N/A')}
					</div>
				</div>

				<!-- Links -->
				<div class="flex flex-wrap gap-3 pt-4 border-t border-gray-200">
					{#if originalImageUrl}
						<a
							href={originalImageUrl}
							download
							target="_blank"
							rel="noopener noreferrer"
							class="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700 flex items-center gap-2"
						>
							<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path>
							</svg>
							Download Original Image
						</a>
						<a
							href={originalImageUrl}
							target="_blank"
							rel="noopener noreferrer"
							class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2"
						>
							<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"></path>
							</svg>
							View Full Resolution
						</a>
					{:else if selectedImage.image.large}
						<a
							href={selectedImage.image.large}
							download
							target="_blank"
							rel="noopener noreferrer"
							class="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700 flex items-center gap-2"
						>
							<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path>
							</svg>
							Download 512px Image
						</a>
					{/if}
					{#if selectedImage.urls.pmc}
						<a
							href={selectedImage.urls.pmc}
							target="_blank"
							rel="noopener noreferrer"
							class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
						>
							View on PMC
						</a>
					{/if}
					{#if selectedImage.urls.pubmed}
						<a
							href={selectedImage.urls.pubmed}
							target="_blank"
							rel="noopener noreferrer"
							class="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700"
						>
							View on PubMed
						</a>
					{/if}
					{#if selectedImage.urls.fulltext}
						<a
							href={selectedImage.urls.fulltext}
							target="_blank"
							rel="noopener noreferrer"
							class="border border-gray-300 px-4 py-2 rounded-lg hover:bg-gray-50"
						>
							Full Text Article
						</a>
					{/if}
					<button
						on:click={saveImageForLater}
						disabled={saving || savedConfirmation}
						class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 disabled:opacity-50"
					>
						{savedConfirmation ? '✓ Saved!' : saving ? 'Saving...' : 'Save for Later'}
					</button>
				</div>
				{/if}
			</div>
		</div>
	</div>
{/if}
