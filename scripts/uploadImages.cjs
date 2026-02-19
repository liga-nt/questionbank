/**
 * Image Upload Script for Firebase Storage
 *
 * Uploads images to Firebase Storage so they can be served to the review app.
 * Skips files that already exist in Storage (safe to re-run).
 *
 * Usage:
 *   node scripts/uploadImages.js              # Upload all 24 question images
 *   node scripts/uploadImages.js questions    # Same as above
 *   node scripts/uploadImages.js specimens    # Upload all specimen images from Specimens/
 *   node scripts/uploadImages.js questions specimens  # Upload both
 *
 * Storage layout:
 *   questions/images/{filename}   e.g. questions/images/q002_skin_keratosis_pilaris.jpeg
 *   specimens/{filename}          e.g. specimens/Some Title (Original).jpg
 *
 * The review app retrieves images using the filename stored in Firestore's
 * imageReference field -- the download URL is resolved at runtime from Storage.
 */

const admin = require('firebase-admin');
const fs = require('fs');
const path = require('path');

const serviceAccount = require('../questionbank-a6803-firebase-adminsdk-fbsvc-ddccebc52f.json');
admin.initializeApp({ credential: admin.credential.cert(serviceAccount) });
const storage = admin.storage();
const bucket = storage.bucket('questionbank-a6803.firebasestorage.app');

const SOURCES = {
  questions: {
    localDir: path.join(__dirname, '..', 'extracted_questions', 'images'),
    storagePrefix: 'questions/images',
    extensions: ['.jpeg', '.jpg', '.png']
  },
  specimens: {
    localDir: path.join(__dirname, '..', 'Specimens'),
    storagePrefix: 'specimens',
    extensions: ['.jpeg', '.jpg', '.png']
  }
};

/**
 * Get the MIME type for a given file extension
 */
function getMimeType(ext) {
  const map = {
    '.jpeg': 'image/jpeg',
    '.jpg': 'image/jpeg',
    '.png': 'image/png'
  };
  return map[ext.toLowerCase()] || 'application/octet-stream';
}

/**
 * Upload a single file to Storage. Returns false if skipped (already exists).
 */
async function uploadFile(localPath, storagePath) {
  // Check if file already exists in Storage
  const file = bucket.file(storagePath);
  const [exists] = await file.exists();

  if (exists) {
    return { uploaded: false, skipped: true };
  }

  const ext = path.extname(localPath).toLowerCase();
  await file.save(fs.readFileSync(localPath), {
    metadata: { contentType: getMimeType(ext) }
  });

  return { uploaded: true, skipped: false };
}

async function uploadSource(sourceName) {
  const source = SOURCES[sourceName];

  if (!source) {
    console.error(`Unknown source: "${sourceName}". Valid: ${Object.keys(SOURCES).join(', ')}`);
    process.exit(1);
  }

  if (!fs.existsSync(source.localDir)) {
    console.error(`Directory not found: ${source.localDir}`);
    return { uploaded: 0, skipped: 0, errors: 0 };
  }

  const allFiles = fs.readdirSync(source.localDir);
  const imageFiles = allFiles.filter(f => source.extensions.includes(path.extname(f).toLowerCase()));

  console.log(`\n[${sourceName}] Found ${imageFiles.length} images in ${source.localDir}`);

  let uploaded = 0;
  let skipped = 0;
  let errors = 0;

  for (let i = 0; i < imageFiles.length; i++) {
    const filename = imageFiles[i];
    const localPath = path.join(source.localDir, filename);
    const storagePath = `${source.storagePrefix}/${filename}`;

    try {
      const result = await uploadFile(localPath, storagePath);
      if (result.uploaded) {
        uploaded++;
        console.log(`  [+] ${filename}`);
      } else {
        skipped++;
        if (sourceName === 'questions') {
          // Only log skips for the small set -- specimens has 1000+ files
          console.log(`  [=] ${filename} (already exists)`);
        }
      }
    } catch (error) {
      errors++;
      console.error(`  [!] ${filename}: ${error.message}`);
    }

    // Progress indicator for large batches (specimens)
    if (sourceName === 'specimens' && (i + 1) % 100 === 0) {
      console.log(`      ... ${i + 1}/${imageFiles.length}`);
    }
  }

  return { uploaded, skipped, errors };
}

async function main() {
  const args = process.argv.slice(2);
  const sources = args.length > 0 ? args : ['questions'];

  console.log('Firebase Storage upload starting...');
  console.log(`Bucket: ${bucket.name}`);

  let totals = { uploaded: 0, skipped: 0, errors: 0 };

  for (const sourceName of sources) {
    const result = await uploadSource(sourceName);
    totals.uploaded += result.uploaded;
    totals.skipped += result.skipped;
    totals.errors += result.errors;
  }

  console.log(`\n--- Upload Summary ---`);
  console.log(`  Uploaded: ${totals.uploaded}`);
  console.log(`  Skipped:  ${totals.skipped} (already in Storage)`);
  console.log(`  Errors:   ${totals.errors}`);

  process.exit(totals.errors > 0 ? 1 : 0);
}

main().catch((error) => {
  console.error('Upload failed:', error);
  process.exit(1);
});
