const https = require('https');
const { formatPrompt, ANALYSIS_PROMPT } = require('../utils/prompts');
const { parseJSON } = require('../utils/parseJSON');

/**
 * Call DeepSeek API for question analysis or generation
 * @param {Object} question - The question object
 * @param {string} apiKey - The DeepSeek API key
 * @param {string} analysisType - Type of analysis: 'explanation' or 'newQuestion'
 * @param {string|null} customPrompt - If provided, used directly instead of template formatting
 * @returns {Promise<Object>} - The analysis result
 */
async function callDeepSeek(question, apiKey, analysisType = 'explanation', customPrompt = null) {
  const prompt = customPrompt || formatPrompt(question, ANALYSIS_PROMPT);

  const requestBody = {
    model: 'deepseek-reasoner',
    messages: [
      {
        role: 'system',
        content: 'You are an expert medical educator. Always respond with valid JSON.'
      },
      {
        role: 'user',
        content: prompt
      }
    ],
    max_tokens: 4096
  };

  return new Promise((resolve, reject) => {
    const options = {
      hostname: 'api.deepseek.com',
      path: '/v1/chat/completions',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${apiKey}`
      }
    };

    const req = https.request(options, (res) => {
      let data = '';

      res.on('data', (chunk) => {
        data += chunk;
      });

      res.on('end', () => {
        try {
          const response = JSON.parse(data);

          if (res.statusCode !== 200) {
            reject(new Error(`DeepSeek API error: ${response.error?.message || data}`));
            return;
          }

          const choice = response.choices[0];
          const content = choice.message.content;

          // DeepSeek reasoner includes reasoning_content
          const reasoningContent = choice.message.reasoning_content || '';

          const parsed = parseJSON(content);

          resolve({
            ...parsed,
            reasoningTrace: reasoningContent, // Include reasoning trace
            tokensUsed: {
              input: response.usage.prompt_tokens,
              output: response.usage.completion_tokens,
              reasoning: response.usage.reasoning_tokens || 0
            }
          });
        } catch (error) {
          reject(new Error(`Failed to parse DeepSeek response: ${error.message}`));
        }
      });
    });

    req.on('error', (error) => {
      reject(new Error(`DeepSeek API request failed: ${error.message}`));
    });

    req.write(JSON.stringify(requestBody));
    req.end();
  });
}

module.exports = { callDeepSeek };
