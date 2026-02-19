const admin = require('firebase-admin');
const { callClaude } = require('../services/claude');
const { callOpenAI } = require('../services/openai');
const { callDeepSeek } = require('../services/deepseek');
const { retryWithBackoff } = require('../utils/retry');
const { logger } = require('firebase-functions');

/**
 * Analyze a question using selected AI models
 * @param {Object} request - The Cloud Function request
 * @returns {Promise<Object>} - The analysis ID
 */
async function analyzeQuestion(request) {
  const { questionId, models, analysisType = 'explanation', sourceCollection = 'questions' } = request.data;
  const userId = request.auth?.uid;
  const userEmail = request.auth?.token?.email;

  // Validate authentication
  if (!userId) {
    throw new Error('Authentication required');
  }

  // Validate input
  if (!questionId || !models || !Array.isArray(models) || models.length === 0) {
    throw new Error('questionId and models array are required');
  }

  // Validate models
  const validModels = ['claude', 'openai', 'deepseek'];
  const invalidModels = models.filter(m => !validModels.includes(m));
  if (invalidModels.length > 0) {
    throw new Error(`Invalid models: ${invalidModels.join(', ')}. Valid models are: ${validModels.join(', ')}`);
  }

  logger.info('Starting analysis', { questionId, models, analysisType, userId });

  // Validate sourceCollection
  const allowedCollections = ['questions', 'generatedQuestions'];
  if (!allowedCollections.includes(sourceCollection)) {
    throw new Error(`Invalid sourceCollection: ${sourceCollection}`);
  }

  // Fetch question from Firestore
  const db = admin.firestore();
  const questionDoc = await db.collection(sourceCollection).doc(questionId).get();

  if (!questionDoc.exists) {
    throw new Error(`Question not found: ${questionId}`);
  }

  const question = questionDoc.data();

  // One analysis document per question -- create on first run, reuse thereafter.
  // Each Generate call only overwrites the specific models that were selected.
  const analysisRef = db.collection('aiAnalysis').doc(questionId);
  const existing = await analysisRef.get();

  if (!existing.exists) {
    await analysisRef.set({
      questionId,
      requestedModels: models,
      requestedBy: userEmail || userId,
      requestedAt: admin.firestore.FieldValue.serverTimestamp(),
      analysisType,
      responses: {}
    });
    logger.info('Created analysis document', { analysisId: analysisRef.id });
  } else {
    // Merge the newly requested models into the existing requestedModels list
    const previousModels = existing.data().requestedModels || [];
    const mergedModels = [...new Set([...previousModels, ...models])];
    await analysisRef.update({
      requestedModels: mergedModels,
      updatedAt: admin.firestore.FieldValue.serverTimestamp()
    });
    logger.info('Reusing analysis document, running models:', { analysisId: analysisRef.id, models });
  }

  // Get API keys from environment (Secret Manager injects them)
  const apiKeys = {
    claude: process.env.ANTHROPIC_API_KEY,
    openai: process.env.OPENAI_API_KEY,
    deepseek: process.env.DEEPSEEK_API_KEY
  };

  // Process each model in parallel
  const modelPromises = models.map(async (model) => {
    const startTime = Date.now();

    try {
      logger.info(`Calling ${model} API`, { analysisId: analysisRef.id });

      let result;

      if (model === 'claude') {
        result = await retryWithBackoff(() =>
          callClaude(question, apiKeys.claude, analysisType)
        );
      } else if (model === 'openai') {
        result = await retryWithBackoff(() =>
          callOpenAI(question, apiKeys.openai, analysisType)
        );
      } else if (model === 'deepseek') {
        result = await retryWithBackoff(() =>
          callDeepSeek(question, apiKeys.deepseek, analysisType)
        );
      }

      // Update analysis document with response
      await analysisRef.update({
        [`responses.${model}`]: {
          status: 'completed',
          requestedAt: admin.firestore.Timestamp.fromDate(new Date(startTime)),
          completedAt: admin.firestore.FieldValue.serverTimestamp(),
          ...result,
          reviewStatus: 'pending',
          reviewedBy: null,
          reviewedAt: null,
          reviewNotes: ''
        }
      });

      logger.info(`${model} analysis completed`, { analysisId: analysisRef.id });
    } catch (error) {
      logger.error(`Error calling ${model}`, { error: error.message, analysisId: analysisRef.id });

      await analysisRef.update({
        [`responses.${model}`]: {
          status: 'failed',
          requestedAt: admin.firestore.Timestamp.fromDate(new Date(startTime)),
          completedAt: admin.firestore.FieldValue.serverTimestamp(),
          error: error.message
        }
      });
    }
  });

  // Wait for all models to complete (or fail)
  await Promise.all(modelPromises);

  logger.info('Analysis complete', { analysisId: analysisRef.id });

  return { analysisId: analysisRef.id };
}

module.exports = analyzeQuestion;
