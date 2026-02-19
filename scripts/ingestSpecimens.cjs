/**
 * Specimen Metadata Ingestion Script
 *
 * Reads the JSON sidecars from Specimens/ and writes one doc per image into
 * the 'specimenImages' Firestore collection.  Each doc includes a
 * searchTokens array (title words + tags) that the front-end queries with
 * array-contains.
 *
 * Images are uploaded separately:  node scripts/uploadImages.cjs specimens
 *
 * Usage:
 *   node scripts/ingestSpecimens.cjs          # skip docs that already exist
 *   node scripts/ingestSpecimens.cjs --force  # overwrite existing docs
 */

const admin = require('firebase-admin');
const fs    = require('fs');
const path  = require('path');

const serviceAccount = require('../questionbank-a6803-firebase-adminsdk-fbsvc-ddccebc52f.json');
admin.initializeApp({ credential: admin.credential.cert(serviceAccount) });
const db = admin.firestore();

const SPECIMENS_DIR = path.join(__dirname, '..', 'Specimens');
const force = process.argv.includes('--force');

function decodeHtmlEntities(str) {
  return str
    .replace(/&quot;/g, '"')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g,  '<')
    .replace(/&gt;/g,  '>')
    .replace(/&#39;/g, "'")
    .replace(/&apos;/g,"'");
}

function generateSearchTokens(title, tags) {
  const tokens = new Set();
  // Split title into individual words
  title.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean).forEach(t => tokens.add(t));
  // Tags are already single terms
  tags.forEach(tag => tokens.add(tag.toLowerCase()));
  return [...tokens];
}

async function ingest() {
  const files     = fs.readdirSync(SPECIMENS_DIR);
  const jsonFiles = files.filter(f => f.endsWith('.jpg.json')).sort();
  console.log(`Found ${jsonFiles.length} specimen JSON sidecars\n`);

  let written = 0, skipped = 0, errors = 0;

  for (let i = 0; i < jsonFiles.length; i++) {
    const jsonFile = jsonFiles[i];
    const jpgFile  = jsonFile.replace('.json', '');   // e.g. "Acute Appendicitis (Original).jpg"
    const jpgPath  = path.join(SPECIMENS_DIR, jpgFile);

    if (!fs.existsSync(jpgPath)) {
      console.warn(`[SKIP] No matching JPG: ${jpgFile}`);
      skipped++;
      continue;
    }

    const metadata      = JSON.parse(fs.readFileSync(path.join(SPECIMENS_DIR, jsonFile), 'utf8'));
    const docId         = metadata.id;                          // Flickr photo ID — unique across collection
    const title         = metadata.title || jpgFile.replace(/ \(Original\)(\(\d+\))?\.jpg$/, '');
    const tags          = metadata.tags || [];
    const description   = decodeHtmlEntities(metadata.description || '');
    const searchTokens  = generateSearchTokens(title, tags);
    const storagePath   = `specimens/${jpgFile}`;              // matches uploadImages.cjs layout

    try {
      const docRef = db.collection('specimenImages').doc(docId);

      if (!force) {
        const existing = await docRef.get();
        if (existing.exists) {
          skipped++;
          continue;
        }
      }

      await docRef.set({
        flickrId: docId,
        title,
        tags,
        description,
        searchTokens,
        storagePath
      });

      written++;
      console.log(`[+] ${docId}: "${title}"`);
    } catch (err) {
      console.error(`[!] ${docId}: ${err.message}`);
      errors++;
    }

    // Progress for large batches
    if ((i + 1) % 100 === 0) {
      console.log(`    ... ${i + 1}/${jsonFiles.length}`);
    }
  }

  console.log(`\n--- Ingestion Summary ---`);
  console.log(`  Written: ${written}`);
  console.log(`  Skipped: ${skipped}`);
  console.log(`  Errors:  ${errors}`);

  process.exit(errors > 0 ? 1 : 0);
}

ingest().catch(err => {
  console.error('Ingestion failed:', err);
  process.exit(1);
});
