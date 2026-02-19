const https = require('https');
const { formatPrompt, ANALYSIS_PROMPT } = require('../utils/prompts');
const { parseJSON } = require('../utils/parseJSON');

/**
 * Call Claude API for question analysis or generation
 * @param {Object} question - The question object
 * @param {string} apiKey - The Anthropic API key
 * @param {string} analysisType - Type of analysis: 'explanation' or 'newQuestion'
 * @param {string|null} customPrompt - If provided, used directly instead of template formatting
 * @returns {Promise<Object>} - The analysis result
 */
async function callClaude(question, apiKey, analysisType = 'explanation', customPrompt = null) {
  const prompt = customPrompt || formatPrompt(question, ANALYSIS_PROMPT);

  const requestBody = {
    model: 'claude-sonnet-4-5-20250929',
    max_tokens: 4096,
    messages: [
      {
        role: 'user',
        content: prompt
      }
    ]
  };

  return new Promise((resolve, reject) => {
    const options = {
      hostname: 'api.anthropic.com',
      path: '/v1/messages',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': apiKey,
        'anthropic-version': '2023-06-01'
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
            reject(new Error(`Claude API error: ${response.error?.message || data}`));
            return;
          }

          const content = response.content[0].text;
          const parsed = parseJSON(content);

          resolve({
            ...parsed,
            tokensUsed: {
              input: response.usage.input_tokens,
              output: response.usage.output_tokens
            }
          });
        } catch (error) {
          reject(new Error(`Failed to parse Claude response: ${error.message}`));
        }
      });
    });

    req.on('error', (error) => {
      reject(new Error(`Claude API request failed: ${error.message}`));
    });

    req.write(JSON.stringify(requestBody));
    req.end();
  });
}

module.exports = { callClaude };
