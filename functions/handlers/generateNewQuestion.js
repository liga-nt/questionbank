const admin = require('firebase-admin');
const { callClaude } = require('../services/claude');
const { callOpenAI } = require('../services/openai');
const { callDeepSeek } = require('../services/deepseek');
const { retryWithBackoff } = require('../utils/retry');
const { formatGenerationPrompt } = require('../utils/prompts');
const { logger } = require('firebase-functions');

/**
 * Generate a new question from a model question + one model's analysis.
 * Input: { questionId, model }
 *   - questionId: the model question's ID in the 'questions' collection
 *   - model: which model's analysis to use AND which model generates the new question
 * Output: { generatedQuestionId }
 */
async function generateNewQuestion(request) {
  const { questionId, model, customInstructions, generatedQuestionId } = request.data;
  const userId = request.auth?.uid;

  if (!userId) {
    throw new Error('Authentication required');
  }

  if (!questionId || !model || !generatedQuestionId) {
    throw new Error('questionId, model, and generatedQuestionId are required');
  }

  const validModels = ['claude', 'openai', 'deepseek'];
  if (!validModels.includes(model)) {
    throw new Error(`Invalid model: ${model}. Valid models are: ${validModels.join(', ')}`);
  }

  // Ensure the target doc ID is scoped to the source question + model
  if (!generatedQuestionId.startsWith(`${questionId}_${model}`)) {
    throw new Error('generatedQuestionId must correspond to the provided questionId and model');
  }

  const db = admin.firestore();

  // Load the model question
  const questionDoc = await db.collection('questions').doc(questionId).get();
  if (!questionDoc.exists) {
    throw new Error(`Question not found: ${questionId}`);
  }
  const question = questionDoc.data();

  // Load the analysis for this question and extract the selected model's response
  const analysisDoc = await db.collection('aiAnalysis').doc(questionId).get();
  if (!analysisDoc.exists) {
    throw new Error(`No analysis found for question: ${questionId}`);
  }
  const analysisData = analysisDoc.data();
  const modelAnalysis = analysisData.responses?.[model];

  if (!modelAnalysis || modelAnalysis.status !== 'completed') {
    throw new Error(`No completed analysis from ${model} for question: ${questionId}`);
  }

  // Format the generation prompt using the question + analysis
  const prompt = formatGenerationPrompt(question, modelAnalysis, customInstructions);

  logger.info('Generating new question', { questionId, model, prompt: prompt.substring(0, 200) });

  // Get API keys
  const apiKeys = {
    claude: process.env.ANTHROPIC_API_KEY,
    openai: process.env.OPENAI_API_KEY,
    deepseek: process.env.DEEPSEEK_API_KEY
  };

  // Call the selected model with the custom prompt
  let result;
  if (model === 'claude') {
    result = await retryWithBackoff(() => callClaude(question, apiKeys.claude, 'newQuestion', prompt));
  } else if (model === 'openai') {
    result = await retryWithBackoff(() => callOpenAI(question, apiKeys.openai, 'newQuestion', prompt));
  } else if (model === 'deepseek') {
    result = await retryWithBackoff(() => callDeepSeek(question, apiKeys.deepseek, 'newQuestion', prompt));
  }

  // Validate the result has the expected shape
  if (!result.questionText || !result.options || !result.correctAnswer) {
    throw new Error('Generated question is missing required fields (questionText, options, correctAnswer)');
  }

  // Store in generatedQuestions collection using the client-provided ID
  await db.collection('generatedQuestions').doc(generatedQuestionId).set({
    sourceQuestionId: questionId,
    sourceModel: model,
    questionText: result.questionText,
    options: result.options,
    correctAnswer: result.correctAnswer,
    hasImage: false,
    imageReference: null,
    imageDescriptor: result.imageDescriptor || null,
    reviewStatus: 'pending',
    reviewedBy: null,
    reviewedAt: null,
    generatedBy: userId,
    generatedAt: admin.firestore.FieldValue.serverTimestamp(),
    tokensUsed: result.tokensUsed || null
  });

  logger.info('Generated question saved', { generatedQuestionId });

  return { generatedQuestionId };
}

module.exports = generateNewQuestion;
