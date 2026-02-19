/**
 * USMLE Question Import Script
 *
 * One-time or incremental import of questions into Firestore.
 * Safe to run multiple times -- existing documents are overwritten with the same data.
 * Image references are resolved at import time by matching the qNNN_ prefix
 * against actual files in extracted_questions/images/.
 *
 * Usage:
 *   node scripts/importQuestions.js                  # Import all block files
 *   node scripts/importQuestions.js block1           # Import only block1
 *   node scripts/importQuestions.js block2 block3    # Import block2 and block3
 *
 * To add a new block of questions:
 *   1. Place your JSON in extracted_questions/ following the same schema as existing files
 *   2. Place any images in extracted_questions/images/ with filenames starting with qNNN_
 *   3. Run: node scripts/importQuestions.js newblock
 *
 * Required JSON schema per question:
 *   { id, block, question_text, options: [{letter, text}], correct_answer, has_image, image_reference }
 */

const admin = require('firebase-admin');
const fs = require('fs');
const path = require('path');

// Initialize Firebase Admin
const serviceAccount = require('../questionbank-a6803-firebase-adminsdk-fbsvc-ddccebc52f.json');
admin.initializeApp({ credential: admin.credential.cert(serviceAccount) });
const db = admin.firestore();

const IMAGES_DIR = path.join(__dirname, '..', 'extracted_questions', 'images');
const QUESTIONS_DIR = path.join(__dirname, '..', 'extracted_questions');

/**
 * Scan the images directory and build a map: questionId (number) -> actual filename
 */
function buildImageMap() {
  const imageMap = {};

  if (!fs.existsSync(IMAGES_DIR)) {
    console.warn('Images directory not found:', IMAGES_DIR);
    return imageMap;
  }

  const files = fs.readdirSync(IMAGES_DIR);
  for (const file of files) {
    const match = file.match(/^q(\d+)_/);
    if (match) {
      imageMap[parseInt(match[1], 10)] = file;
    }
  }

  console.log(`Found ${Object.keys(imageMap).length} images in images/`);
  return imageMap;
}

/**
 * Validate a question object against the expected schema
 */
function validateQuestion(question, blockLabel) {
  const errors = [];

  if (typeof question.id !== 'number') errors.push('id must be a number');
  if (typeof question.block !== 'number') errors.push('block must be a number');
  if (typeof question.question_text !== 'string' || !question.question_text.trim()) {
    errors.push('question_text is required');
  }
  if (!Array.isArray(question.options) || question.options.length < 2) {
    errors.push('options must be an array with at least 2 items');
  } else {
    for (const opt of question.options) {
      if (!opt.letter || !opt.text) errors.push(`option missing letter or text in Q${question.id}`);
    }
  }
  if (!question.correct_answer) errors.push('correct_answer is required');

  if (errors.length > 0) {
    console.error(`  [INVALID] ${blockLabel} Q${question.id}: ${errors.join('; ')}`);
    return false;
  }
  return true;
}

/**
 * Resolve which block files to import based on CLI args
 */
function resolveBlockFiles(args) {
  // If specific blocks are requested (e.g. "block1", "block2")
  if (args.length > 0) {
    return args.map(arg => {
      const candidate = `usmle_questions_${arg}.json`;
      const fullPath = path.join(QUESTIONS_DIR, candidate);
      if (!fs.existsSync(fullPath)) {
        console.error(`File not found: ${candidate}`);
        process.exit(1);
      }
      return candidate;
    });
  }

  // Default: import all block files (block1, block2, block3)
  return [
    'usmle_questions_block1.json',
    'usmle_questions_block2.json',
    'usmle_questions_block3.json'
  ];
}

async function importQuestions() {
  const args = process.argv.slice(2);
  const blockFiles = resolveBlockFiles(args);
  const imageMap = buildImageMap();

  console.log(`\nImporting ${blockFiles.length} file(s): ${blockFiles.join(', ')}\n`);

  let totalImported = 0;
  let totalSkipped = 0;
  let imageFixups = 0;
  let batch = db.batch();
  let batchCount = 0;

  for (const blockFile of blockFiles) {
    const filePath = path.join(QUESTIONS_DIR, blockFile);
    console.log(`Reading ${blockFile}...`);

    const fileContent = fs.readFileSync(filePath, 'utf8');
    const data = JSON.parse(fileContent);

    if (!data.questions || !Array.isArray(data.questions)) {
      console.error(`  No questions array found in ${blockFile}`);
      continue;
    }

    console.log(`  Found ${data.questions.length} questions`);

    for (const question of data.questions) {
      if (!validateQuestion(question, blockFile)) {
        totalSkipped++;
        continue;
      }

      // Resolve image reference: use actual filename from disk if available
      let resolvedImageRef = question.image_reference;
      if (question.has_image && imageMap[question.id]) {
        if (resolvedImageRef !== imageMap[question.id]) {
          console.log(`  Q${question.id}: fixed image ref "${resolvedImageRef}" -> "${imageMap[question.id]}"`);
          imageFixups++;
        }
        resolvedImageRef = imageMap[question.id];
      } else if (question.has_image && !imageMap[question.id]) {
        console.warn(`  Q${question.id}: has_image=true but no matching image file found`);
      }

      const docId = `block${question.block}_q${question.id}`;
      const docRef = db.collection('questions').doc(docId);

      batch.set(docRef, {
        questionId: question.id,
        block: question.block,
        questionText: question.question_text,
        options: question.options,
        correctAnswer: question.correct_answer,
        hasImage: question.has_image,
        imageReference: resolvedImageRef,
        createdAt: admin.firestore.FieldValue.serverTimestamp(),
        updatedAt: admin.firestore.FieldValue.serverTimestamp(),
        source: data.metadata.source,
        sourceDate: data.metadata.date
      });

      totalImported++;
      batchCount++;

      if (batchCount >= 500) {
        await batch.commit();
        console.log(`  Committed batch of ${batchCount}`);
        batch = db.batch();
        batchCount = 0;
      }
    }
  }

  if (batchCount > 0) {
    await batch.commit();
    console.log(`  Committed final batch of ${batchCount}`);
  }

  console.log(`\n--- Import Summary ---`);
  console.log(`  Imported:     ${totalImported}`);
  console.log(`  Skipped:      ${totalSkipped}`);
  console.log(`  Image fixups: ${imageFixups}`);

  // Verify
  const snapshot = await db.collection('questions').get();
  console.log(`  Firestore total: ${snapshot.size} questions`);

  process.exit(0);
}

importQuestions().catch((error) => {
  console.error('Import failed:', error);
  process.exit(1);
});
