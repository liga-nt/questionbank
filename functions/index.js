const functions = require('firebase-functions');
const admin = require('firebase-admin');
const { onCall } = require('firebase-functions/v2/https');
const { defineSecret } = require('firebase-functions/params');

// Initialize Firebase Admin (only once)
if (!admin.apps.length) {
  admin.initializeApp();
}

// Define secrets for AI API keys
const ANTHROPIC_API_KEY = defineSecret('ANTHROPIC_API_KEY');
const OPENAI_API_KEY = defineSecret('OPENAI_API_KEY');
const DEEPSEEK_API_KEY = defineSecret('DEEPSEEK_API_KEY');

// Import handlers
const analyzeQuestion = require('./handlers/analyzeQuestion');
const generateNewQuestion = require('./handlers/generateNewQuestion');
const updateReviewStatus = require('./handlers/updateReviewStatus');
const saveImage = require('./handlers/saveImage');

exports.searchImages = functions.https.onRequest(async (req, res) => {
  // Enable CORS
  res.set('Access-Control-Allow-Origin', '*');

  if (req.method === 'OPTIONS') {
    res.set('Access-Control-Allow-Methods', 'GET');
    res.set('Access-Control-Allow-Headers', 'Content-Type');
    res.set('Access-Control-Max-Age', '3600');
    res.status(204).send('');
    return;
  }

  const query = req.query.query || '';
  const page = parseInt(req.query.page || '1');
  const perPage = parseInt(req.query.perPage || '20');
  const license = req.query.lic || '';
  const imageType = req.query.it || '';
  const specialty = req.query.sp || '';

  if (!query) {
    res.status(400).json({ error: 'Query parameter is required' });
    return;
  }

  try {
    const startIndex = (page - 1) * perPage + 1;
    const endIndex = page * perPage;

    const licenseParam = license ? `&lic=${encodeURIComponent(license)}` : '';
    const imageTypeParam = imageType ? `&it=${encodeURIComponent(imageType)}` : '';
    const specialtyParam = specialty ? `&sp=${encodeURIComponent(specialty)}` : '';
    const apiUrl = `https://openi.nlm.nih.gov/api/search?query=${encodeURIComponent(query)}&m=${startIndex}&n=${endIndex}${licenseParam}${imageTypeParam}${specialtyParam}`;

    const response = await fetch(apiUrl);

    if (!response.ok) {
      throw new Error(`Open-i API error: ${response.status}`);
    }

    const data = await response.json();

    const filteredResults = data.list ? data.list.map(item => ({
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
      image: {
        id: item.image?.id || '',
        caption: item.image?.caption || '',
        thumb: item.imgThumb ? `https://openi.nlm.nih.gov${item.imgThumb}` : '',
        large: item.imgLarge ? `https://openi.nlm.nih.gov${item.imgLarge}` : '',
        thumbLarge: item.imgThumbLarge ? `https://openi.nlm.nih.gov${item.imgThumbLarge}` : '',
        grid150: item.imgGrid150 ? `https://openi.nlm.nih.gov${item.imgGrid150}` : ''
      },
      urls: {
        pmc: item.pmc_url || '',
        pubmed: item.pubMed_url || '',
        fulltext: item.fulltext_html_url || ''
      },
      outcomes: Array.isArray(item.Outcome) ? item.Outcome.map(o => ({
        score: o['@score'] || '',
        text: o['#text'] || ''
      })) : [],
      mesh: {
        minor: item.MeSH?.minor || [],
        major: item.MeSH?.major || []
      },
      problems: item.Problems || ''
    })) : [];

    res.json({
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
    res.status(500).json({
      error: 'Failed to fetch images',
      details: error.message
    });
  }
});

exports.getOriginalImage = functions.https.onRequest(async (req, res) => {
  // Enable CORS
  res.set('Access-Control-Allow-Origin', '*');

  if (req.method === 'OPTIONS') {
    res.set('Access-Control-Allow-Methods', 'GET');
    res.set('Access-Control-Allow-Headers', 'Content-Type');
    res.set('Access-Control-Max-Age', '3600');
    res.status(204).send('');
    return;
  }

  const pmcid = req.query.pmcid || '';
  const imageId = req.query.imageId || '';

  console.log('=== Get Original Image Called ===');
  console.log('PMCID:', pmcid);
  console.log('Image ID:', imageId);

  if (!pmcid) {
    res.status(400).json({ error: 'PMCID is required' });
    return;
  }

  try {
    // Extract numeric PMCID (remove "PMC" prefix if present)
    const numericPmcid = pmcid.replace(/^PMC/i, '');
    console.log('Numeric PMCID:', numericPmcid);

    // Try multiple approaches to get the original image
    const possibleUrls = [];
    console.log('\n--- Approach 1: Direct URL patterns ---');

    // Pattern 1: Direct figure image (most common for single images)
    if (imageId) {
      // Extract figure number from image ID (e.g., "PMC2744906_1471-2261-9-40-2.png" -> "2")
      const figMatch = imageId.match(/[-_](\d+)\.(png|jpg|gif|tif)/i);
      console.log('Figure match:', figMatch);
      if (figMatch) {
        const figNum = figMatch[1];
        console.log('Figure number:', figNum);
        possibleUrls.push(
          `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/${imageId}`,
          `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/figure${figNum}.jpg`,
          `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/fig${figNum}.jpg`
        );
      }
    }
    console.log('URLs from pattern matching:', possibleUrls.length);

    // Approach 2: Fetch article XML to get exact image paths
    console.log('\n--- Approach 2: XML Metadata ---');
    try {
      const xmlUrl = `https://www.ncbi.nlm.nih.gov/pmc/oai/oai.cgi?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:${numericPmcid}&metadataPrefix=pmc`;
      console.log('Fetching XML from:', xmlUrl);
      const xmlResponse = await fetch(xmlUrl);
      console.log('XML Response status:', xmlResponse.status);

      if (xmlResponse.ok) {
        const xmlText = await xmlResponse.text();
        console.log('XML length:', xmlText.length);
        console.log('XML preview (first 500 chars):', xmlText.substring(0, 500));

        // Extract image hrefs from the XML
        const graphicRegex = /<graphic[^>]*xlink:href="([^"]+)"/gi;
        let match;
        let graphicCount = 0;
        while ((match = graphicRegex.exec(xmlText)) !== null) {
          const href = match[1];
          graphicCount++;
          console.log(`Found graphic ${graphicCount}:`, href);

          // Check if href already has an image extension
          if (href.match(/\.(jpg|jpeg|png|gif|tif|tiff)$/i)) {
            // Already has extension, use as-is
            possibleUrls.push(
              `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/${href}`
            );
          } else {
            // No extension, try adding common ones
            possibleUrls.push(
              `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/${href}.jpg`,
              `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/${href}.png`,
              `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/${href}.tif`,
              `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/${href}.gif`
            );
          }
        }
        console.log('Total graphics found in XML:', graphicCount);

        // Also look for supplementary material
        const suppRegex = /<supplementary-material[^>]*xlink:href="([^"]+)"/gi;
        let suppCount = 0;
        while ((match = suppRegex.exec(xmlText)) !== null) {
          const href = match[1];
          suppCount++;
          console.log(`Found supplementary material ${suppCount}:`, href);
          if (href.match(/\.(jpg|png|tif|gif)$/i)) {
            possibleUrls.push(
              `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/bin/${href}`
            );
          }
        }
        console.log('Total supplementary materials found:', suppCount);
      }
    } catch (xmlError) {
      console.error('Error fetching PMC XML:', xmlError);
    }

    // Approach 3: Try to construct tileshop URL for high-res images
    console.log('\n--- Approach 3: Tileshop URLs ---');
    if (imageId) {
      const idMatch = imageId.match(/PMC(\d+)/);
      console.log('Tileshop ID match:', idMatch);
      if (idMatch) {
        const imgNum = idMatch[1];
        console.log('Tileshop image number:', imgNum);
        possibleUrls.push(
          `https://www.ncbi.nlm.nih.gov/corecgi/tileshop/tileshop.fcgi?p=PMC3&id=${imgNum}&s=100&r=1&c=1`
        );
      }
    }

    // Remove duplicates
    const uniqueUrls = [...new Set(possibleUrls)];
    console.log('\n--- Testing URLs ---');
    console.log('Total unique URLs to test:', uniqueUrls.length);
    console.log('URLs:', uniqueUrls);

    // Test each URL to find the first working one
    for (let i = 0; i < uniqueUrls.length; i++) {
      const testUrl = uniqueUrls[i];
      console.log(`Testing URL ${i + 1}/${uniqueUrls.length}:`, testUrl);
      try {
        const response = await fetch(testUrl, { method: 'HEAD' });
        console.log(`  Status: ${response.status}`);
        if (response.ok) {
          const contentType = response.headers.get('content-type');
          console.log(`  Content-Type: ${contentType}`);
          if (contentType && contentType.startsWith('image/')) {
            console.log('  ✓ FOUND WORKING IMAGE!');
            res.json({
              originalUrl: testUrl,
              source: 'pmc-direct',
              pmcid: `PMC${numericPmcid}`
            });
            return;
          }
        }
      } catch (e) {
        console.log(`  Error: ${e.message}`);
      }
    }
    console.log('No working URLs found from direct testing.');

    // Approach 4: Try dedicated figure page
    // Handles imageIds like "Fig1", "fig_1", but also bare references like "F1", "F2"
    console.log('\n--- Approach 4: Dedicated Figure Page ---');
    if (imageId) {
      // Build candidate figure page IDs to try
      const figurePageIds = [imageId];
      // If imageId is a bare figure ref like "F1", also try "Fig1"
      const bareMatch = imageId.match(/^F(\d+)$/i);
      if (bareMatch) {
        figurePageIds.push(`Fig${bareMatch[1]}`);
      }

      for (const figId of figurePageIds) {
        try {
          const figureUrl = `https://pmc.ncbi.nlm.nih.gov/articles/PMC${numericPmcid}/figure/${figId}/`;
          console.log('Fetching figure page:', figureUrl);
          const figureResponse = await fetch(figureUrl, {
            headers: {
              'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
          });
          console.log('Figure response status:', figureResponse.status);

          if (figureResponse.ok) {
            const html = await figureResponse.text();
            console.log('Figure page HTML length:', html.length);

            // Look for CDN image URLs in src attributes
            const srcRegex = /src="(https:\/\/cdn\.ncbi\.nlm\.nih\.gov\/pmc\/blobs\/[^"]+\.(jpg|jpeg|png|gif|tif|tiff))"/gi;
            const match = srcRegex.exec(html);
            if (match) {
              const imageUrl = match[1];
              console.log('Found image on figure page:', imageUrl);
              res.json({
                originalUrl: imageUrl,
                source: 'pmc-figure-page',
                pmcid: `PMC${numericPmcid}`
              });
              return;
            } else {
              console.log('No CDN image URL found in figure page');
            }
          }
        } catch (figureError) {
          console.error('Error fetching figure page:', figureError);
        }
      }
    }

    // All approaches failed
    console.log('\n--- All approaches failed ---');
    res.status(404).json({
      error: 'Could not find original image URL',
      pmcid: `PMC${numericPmcid}`,
      imageId,
      suggestion: `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC${numericPmcid}/`,
      testedUrls: uniqueUrls.slice(0, 10)
    });

  } catch (error) {
    console.error('=== ERROR in getOriginalImage ===');
    console.error('Error details:', error);
    res.status(500).json({
      error: 'Failed to fetch original image',
      details: error.message
    });
  }
});

// Gen 2 Cloud Functions for USMLE Review System
exports.analyzeQuestion = onCall(
  {
    secrets: [ANTHROPIC_API_KEY, OPENAI_API_KEY, DEEPSEEK_API_KEY],
    timeoutSeconds: 300,
    memory: '1GiB'
  },
  analyzeQuestion
);

exports.generateNewQuestion = onCall(
  {
    secrets: [ANTHROPIC_API_KEY, OPENAI_API_KEY, DEEPSEEK_API_KEY],
    timeoutSeconds: 300,
    memory: '1GiB'
  },
  generateNewQuestion
);

exports.updateReviewStatus = onCall(
  {
    timeoutSeconds: 60,
    memory: '256MiB'
  },
  updateReviewStatus
);

exports.saveImage = onCall(
  {
    timeoutSeconds: 120,
    memory: '512MiB'
  },
  saveImage
);
