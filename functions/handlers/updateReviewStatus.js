const admin = require('firebase-admin');
const { logger } = require('firebase-functions');

/**
 * Update the review status of an AI analysis response
 * @param {Object} request - The Cloud Function request
 * @returns {Promise<Object>} - Success confirmation
 */
async function updateReviewStatus(request) {
  const { analysisId, model, reviewStatus, reviewNotes = '' } = request.data;
  const userId = request.auth?.uid;
  const userEmail = request.auth?.token?.email;

  // Validate authentication
  if (!userId) {
    throw new Error('Authentication required');
  }

  // Validate input
  if (!analysisId || !model || !reviewStatus) {
    throw new Error('analysisId, model, and reviewStatus are required');
  }

  // Validate reviewStatus
  const validStatuses = ['accepted', 'rejected', 'pending'];
  if (!validStatuses.includes(reviewStatus)) {
    throw new Error(`Invalid reviewStatus: ${reviewStatus}. Valid statuses are: ${validStatuses.join(', ')}`);
  }

  logger.info('Updating review status', { analysisId, model, reviewStatus, userId });

  // Get Firestore reference
  const db = admin.firestore();
  const analysisRef = db.collection('aiAnalysis').doc(analysisId);

  // Check if document exists
  const analysisDoc = await analysisRef.get();
  if (!analysisDoc.exists) {
    throw new Error(`Analysis not found: ${analysisId}`);
  }

  const analysisData = analysisDoc.data();

  // Check if the model response exists
  if (!analysisData.responses || !analysisData.responses[model]) {
    throw new Error(`Model response not found: ${model}`);
  }

  // Update the specific model's review status
  await analysisRef.update({
    [`responses.${model}.reviewStatus`]: reviewStatus,
    [`responses.${model}.reviewedBy`]: userEmail || userId,
    [`responses.${model}.reviewedAt`]: admin.firestore.FieldValue.serverTimestamp(),
    [`responses.${model}.reviewNotes`]: reviewNotes
  });

  logger.info('Review status updated', { analysisId, model, reviewStatus });

  return {
    success: true,
    analysisId,
    model,
    reviewStatus
  };
}

module.exports = updateReviewStatus;
