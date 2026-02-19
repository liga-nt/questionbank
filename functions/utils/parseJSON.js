/**
 * Safely extract and parse JSON from LLM output.
 *
 * LLMs frequently wrap JSON in markdown code fences:
 *   ```json
 *   { ... }
 *   ```
 * Some also add preamble text before or after the block.
 * This handles all of those cases, falling back to a raw parse
 * if no code fence is detected.
 */
function parseJSON(text) {
  // 1. Try to pull JSON out of a markdown code fence (with or without "json" label)
  const fenceMatch = text.match(/```(?:json)?\s*\n?([\s\S]*?)\n?\s*```/);
  if (fenceMatch) {
    return JSON.parse(fenceMatch[1].trim());
  }

  // 2. No fence found -- try a direct parse (works when the model returns bare JSON)
  return JSON.parse(text.trim());
}

module.exports = { parseJSON };
