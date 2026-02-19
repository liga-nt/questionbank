/**
 * Prompt templates for AI model interactions
 */

const ANALYSIS_PROMPT = `You are an expert medical educator evaluating USMLE Step 1 practice questions.

Analyze the following question and provide:
1. For each WRONG answer option, explain specifically WHY it is wrong. Focus on the clinical reasoning, pathophysiology, or diagnostic approach that makes it incorrect.
2. For the CORRECT answer, explain WHY it is right. Include relevant clinical reasoning, pathophysiology, diagnostic criteria, or treatment principles.
3. Evaluate whether this is a good USMLE-style question. Consider:
   - Does it test clinical reasoning vs. pure memorization?
   - Is the clinical vignette realistic and complete?
   - Are the distractors plausible but clearly wrong?
   - Does it assess competency relevant to medical practice?

Question:
{questionText}

Options:
{options}

Correct Answer: {correctAnswer}

Respond in JSON format with this exact structure:
{
  "wrongOptionExplanations": {
    "B": "explanation for why B is wrong",
    "C": "explanation for why C is wrong",
    ...
  },
  "correctAnswerExplanation": "explanation for why the correct answer is right",
  "qualityAssessment": "assessment of the question quality"
}`;

const GENERATE_FROM_ANALYSIS_PROMPT = `You are an expert medical educator creating USMLE Step 1 practice questions.

You have been given an original USMLE model question and a detailed analysis of that question. Use both to create a new, original question that tests the same clinical concept.

ORIGINAL MODEL QUESTION:
{questionText}

ORIGINAL OPTIONS:
{options}

CORRECT ANSWER: {correctAnswer}

DETAILED ANALYSIS OF THE MODEL QUESTION:
Why the correct answer ({correctAnswer}) is right:
{correctAnswerExplanation}

Why the wrong options are wrong:
{wrongOptionExplanations}

Quality notes about this question:
{qualityAssessment}

Using this original question and its analysis as a model, create a NEW question that:
- Tests the SAME clinical concept or knowledge point
- Uses a DIFFERENT clinical scenario (different patient, presentation, or context)
- Has distractors that are plausible for the same reasons the original distractors were plausible
- Matches the difficulty level of the original
- Follows USMLE Step 1 formatting guidelines
- Has 4-5 answer choices
{imageInstructions}
{customInstructions}
Return ONLY a JSON object with this exact structure:
{
  "questionText": "complete clinical vignette ending with the question stem",
  "options": [
    { "letter": "A", "text": "option text" },
    { "letter": "B", "text": "option text" },
    { "letter": "C", "text": "option text" },
    { "letter": "D", "text": "option text" },
    { "letter": "E", "text": "option text" }
  ],
  "correctAnswer": "B"{imageDescriptorSchema}
}`;

function imageNote(question) {
  if (question.hasImage && question.imageReference) {
    return `\n\nThis question is accompanied by a high definition image entitled: ${question.imageReference}`;
  }
  if (question.imageDescriptor) {
    return `\n\nThis question is intended to be accompanied by an image: ${question.imageDescriptor}`;
  }
  return '';
}

/**
 * Format a prompt template with question data
 */
function formatPrompt(question, template) {
  const optionsText = question.options
    .map(opt => `${opt.letter}. ${opt.text}`)
    .join('\n');

  return template
    .replace('{questionText}', question.questionText + imageNote(question))
    .replace('{options}', optionsText)
    .replace('{correctAnswer}', question.correctAnswer);
}

/**
 * Format the generation prompt with question + analysis data.
 * This is the prompt sent when creating a new question from a model question.
 */
function formatGenerationPrompt(question, analysis, customInstructions) {
  const optionsText = question.options
    .map(opt => `${opt.letter}. ${opt.text}`)
    .join('\n');

  const wrongExplanations = Object.entries(analysis.wrongOptionExplanations || {})
    .map(([letter, explanation]) => `  ${letter}. ${explanation}`)
    .join('\n');

  const hasImage = question.hasImage && question.imageReference;

  const imageInstructions = hasImage
    ? `\nSince the original question includes an image, write your new question with the assumption that a similar relevant image will be available to the student. Do not describe the image within the question text itself.\nInclude an "imageDescriptor" field in your response: a single sentence describing what image should accompany this question.\n`
    : '';

  const imageDescriptorSchema = hasImage
    ? `,\n  "imageDescriptor": "One-line description of the image to include"`
    : '';

  const customInstructionsText = customInstructions?.trim()
    ? `\nAdditional instructions from the reviewer:\n${customInstructions.trim()}\n`
    : '';

  return GENERATE_FROM_ANALYSIS_PROMPT
    .replace('{questionText}', question.questionText + imageNote(question))
    .replace('{options}', optionsText)
    .replace('{correctAnswer}', question.correctAnswer)
    .replace('{correctAnswerExplanation}', analysis.correctAnswerExplanation || '')
    .replace('{wrongOptionExplanations}', wrongExplanations)
    .replace('{qualityAssessment}', analysis.qualityAssessment || '')
    .replace('{imageInstructions}', imageInstructions)
    .replace('{customInstructions}', customInstructionsText)
    .replace('{imageDescriptorSchema}', imageDescriptorSchema);
}

module.exports = {
  ANALYSIS_PROMPT,
  GENERATE_FROM_ANALYSIS_PROMPT,
  formatPrompt,
  formatGenerationPrompt
};
