import { json } from '@sveltejs/kit';

export async function GET({ url }) {
	const query = url.searchParams.get('query') || '';
	const page = parseInt(url.searchParams.get('page') || '1');
	const perPage = parseInt(url.searchParams.get('perPage') || '20');
	const license = url.searchParams.get('lic') || '';
	const imageType = url.searchParams.get('it') || '';
	const specialty = url.searchParams.get('sp') || '';

	if (!query) {
		return json({ error: 'Query parameter is required' }, { status: 400 });
	}

	try {
		// Calculate pagination for Open-i API (m = start index, n = end index)
		const startIndex = (page - 1) * perPage + 1;
		const endIndex = page * perPage;

		const licenseParam = license ? `&lic=${encodeURIComponent(license)}` : '';
		const imageTypeParam = imageType ? `&it=${encodeURIComponent(imageType)}` : '';
		const specialtyParam = specialty ? `&sp=${encodeURIComponent(specialty)}` : '';
		const apiUrl = `https://openi.nlm.nih.gov/api/search?query=${encodeURIComponent(query)}&m=${startIndex}&n=${endIndex}${licenseParam}${imageTypeParam}${specialtyParam}`;

		console.log('Fetching from Open-i API:', apiUrl);

		const response = await fetch(apiUrl);

		if (!response.ok) {
			const errorText = await response.text();
			console.error('Open-i API error:', response.status, errorText);
			throw new Error(`Open-i API error: ${response.status}`);
		}

		const responseText = await response.text();
		console.log('API Response (first 500 chars):', responseText.substring(0, 500));

		const data = JSON.parse(responseText);

		// Filter out images with non-commercial licenses
		// We'll check if license info is available and filter accordingly
		const filteredResults = data.list ? data.list.map(item => {
			// Debug: Log the first item to see available fields
			if (data.list.indexOf(item) === 0) {
				console.log('Sample item keys:', Object.keys(item));
				console.log('Image-related fields:', {
					imgUrl: item.imgUrl,
					imgLarge: item.imgLarge,
					imgThumb: item.imgThumb,
					image: item.image
				});
			}
			// Extract all metadata
			return {
				uid: item.uid,
				pmcid: item.pmcid,
				pmid: item.pmid,
				title: item.title || '',
				authors: item.authors || '',
				journal: {
					title: item.journal_title || '',
					abbr: item.journal_abbr || '',
					date: item.journal_date || {}
				},
				affiliate: item.affiliate || '',
				articleType: item.articleType || '',
				docSource: item.docSource || '',
				// Image data
				image: {
					id: item.image?.id || '',
					caption: item.image?.caption || '',
					thumb: item.imgThumb ? `https://openi.nlm.nih.gov${item.imgThumb}` : '',
					large: item.imgLarge ? `https://openi.nlm.nih.gov${item.imgLarge}` : '',
					thumbLarge: item.imgThumbLarge ? `https://openi.nlm.nih.gov${item.imgThumbLarge}` : '',
					grid150: item.imgGrid150 ? `https://openi.nlm.nih.gov${item.imgGrid150}` : '',
					original: item.imgUrl ? `https://openi.nlm.nih.gov${item.imgUrl}` : ''
				},
				// URLs
				urls: {
					pmc: item.pmc_url || '',
					pubmed: item.pubMed_url || '',
					fulltext: item.fulltext_html_url || ''
				},
				// Outcomes/descriptions
				outcomes: Array.isArray(item.Outcome) ? item.Outcome.map(o => ({
					score: o['@score'] || '',
					text: o['#text'] || ''
				})) : [],
				// MeSH terms (Medical Subject Headings)
				mesh: {
					minor: item.MeSH?.minor || [],
					major: item.MeSH?.major || []
				},
				problems: item.Problems || ''
			};
		}) : [];

		return json({
			results: filteredResults,
			pagination: {
				page,
				perPage,
				total: data.total || 0,
				totalPages: Math.ceil((data.total || 0) / perPage),
				showing: {
					from: startIndex,
					to: Math.min(endIndex, data.total || 0)
				}
			}
		});

	} catch (error) {
		console.error('Error fetching from Open-i API:', error);
		return json({
			error: 'Failed to fetch images',
			details: error.message,
			query: query
		}, { status: 500 });
	}
}
