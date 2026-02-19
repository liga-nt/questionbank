const admin = require('firebase-admin');
const crypto = require('crypto');
const { logger } = require('firebase-functions');

/**
 * Save an image for later use.
 * PubMed images are downloaded from their source URL and uploaded to saved-images/.
 * Specimen images are referenced in-place (already in Firebase Storage).
 *
 * Input: { imageUrl, specimenStoragePath, title, description, tags, source }
 *   - source: 'pubmed' | 'specimen'
 *   - imageUrl: (pubmed only) URL to download the image from
 *   - specimenStoragePath: (specimen only) existing Storage path under specimens/
 * Output: { id, storagePath }
 */
async function saveImage(request) {
  const { imageUrl, specimenStoragePath, title, description, tags, source } = request.data;
  const userId = request.auth?.uid;

  if (!userId) {
    throw new Error('Authentication required');
  }
  if (!title) {
    throw new Error('title is required');
  }
  if (source !== 'pubmed' && source !== 'specimen') {
    throw new Error('source must be "pubmed" or "specimen"');
  }
  if (source === 'pubmed' && !imageUrl) {
    throw new Error('imageUrl is required for pubmed source');
  }
  if (source === 'specimen' && !specimenStoragePath) {
    throw new Error('specimenStoragePath is required for specimen source');
  }

  const db = admin.firestore();
  let finalStoragePath;

  if (source === 'pubmed') {
    const response = await fetch(imageUrl, {
      headers: { 'User-Agent': 'Mozilla/5.0 (compatible; QuestionBank/1.0)' },
      redirect: 'follow'
    });
    if (!response.ok) {
      throw new Error(`Failed to fetch image: ${response.status} ${response.statusText}`);
    }

    const buffer = Buffer.from(await response.arrayBuffer());
    const contentType = response.headers.get('content-type') || 'image/jpeg';
    const ext = contentType.includes('png') ? 'png' : contentType.includes('gif') ? 'gif' : 'jpg';
    const uuid = crypto.randomUUID();
    finalStoragePath = `saved-images/${uuid}.${ext}`;

    const bucket = admin.storage().bucket();
    const file = bucket.file(finalStoragePath);
    await file.save(buffer, { contentType });

    logger.info('Uploaded PubMed image to Storage', { finalStoragePath, size: buffer.length });
  } else {
    // Specimen: reference existing path, no copy needed
    finalStoragePath = specimenStoragePath;
  }

  // Create metadata doc
  const docRef = db.collection('savedImages').doc();
  await docRef.set({
    storagePath: finalStoragePath,
    title,
    description: description || '',
    tags: tags || [],
    source,
    sourceUrl: imageUrl || null,
    savedAt: admin.firestore.FieldValue.serverTimestamp(),
    savedBy: userId
  });

  logger.info('Saved image metadata', { id: docRef.id, source, storagePath: finalStoragePath });
  return { id: docRef.id, storagePath: finalStoragePath };
}

module.exports = saveImage;
