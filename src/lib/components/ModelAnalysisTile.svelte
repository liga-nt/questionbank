<script>
  import { createEventDispatcher } from 'svelte';

  export let model;
  export let analysis;
  export let selected = false;
  export let showSelect = true;

  const dispatch = createEventDispatcher();

  const modelNames = {
    claude: 'Claude Sonnet 4.5',
    openai: 'GPT 4.1',
    deepseek: 'DeepSeek Reasoner'
  };
</script>

<div
  class="bg-white shadow-md rounded-lg p-6 mb-4 border-2 transition-colors {selected
    ? 'border-blue-500 bg-blue-50'
    : 'border-gray-200'}"
>
  <div class="flex items-center justify-between mb-4">
    <h3 class="text-lg font-semibold text-gray-900">{modelNames[model]}</h3>
    <div class="flex items-center space-x-2">
      {#if analysis.status === 'completed'}
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
          ✓ Completed
        </span>
      {:else if analysis.status === 'failed'}
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
          ✗ Failed
        </span>
      {:else}
        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
          ⋯ Pending
        </span>
      {/if}
    </div>
  </div>

  {#if analysis.status === 'completed'}
    <div class="space-y-4">
      <!-- Wrong Option Explanations -->
      <div>
        <h4 class="font-semibold text-gray-700 text-sm mb-2">Wrong Option Explanations:</h4>
        <div class="space-y-2">
          {#each Object.entries(analysis.wrongOptionExplanations || {}) as [letter, explanation]}
            <div class="bg-white p-3 rounded-md border border-gray-200">
              <div class="flex items-start">
                <span class="inline-flex items-center justify-center w-6 h-6 rounded-full bg-red-100 text-red-800 text-sm font-bold mr-2 flex-shrink-0">
                  {letter}
                </span>
                <p class="text-gray-700 text-sm flex-1">{explanation}</p>
              </div>
            </div>
          {/each}
        </div>
      </div>

      <!-- Correct Answer Explanation -->
      <div>
        <h4 class="font-semibold text-gray-700 text-sm mb-2">Correct Answer Explanation:</h4>
        <div class="bg-green-50 p-3 rounded-md border border-green-200">
          <p class="text-gray-800 text-sm">{analysis.correctAnswerExplanation}</p>
        </div>
      </div>

      <!-- Quality Assessment -->
      <div>
        <h4 class="font-semibold text-gray-700 text-sm mb-2">Question Quality:</h4>
        <div class="bg-blue-50 p-3 rounded-md border border-blue-200">
          <p class="text-gray-800 text-sm">{analysis.qualityAssessment}</p>
        </div>
      </div>

      <!-- DeepSeek Reasoning Trace -->
      {#if model === 'deepseek' && analysis.reasoningTrace}
        <details class="group">
          <summary class="cursor-pointer font-semibold text-gray-700 text-sm">
            <span class="group-open:rotate-90 inline-block transition-transform">▶</span>
            Reasoning Trace
          </summary>
          <div class="mt-2 bg-gray-50 p-3 rounded-md border border-gray-200">
            <p class="text-gray-600 text-xs whitespace-pre-wrap">{analysis.reasoningTrace}</p>
          </div>
        </details>
      {/if}

      <!-- Token Usage -->
      {#if analysis.tokensUsed}
        <div class="text-xs text-gray-400 border-t pt-2">
          Tokens: {analysis.tokensUsed.input.toLocaleString()} in / {analysis.tokensUsed.output.toLocaleString()} out
          {#if analysis.tokensUsed.reasoning}, {analysis.tokensUsed.reasoning.toLocaleString()} reasoning{/if}
        </div>
      {/if}

      <!-- Select button (only shown when caller needs it) -->
      {#if showSelect}
        <div class="pt-3 border-t">
          <button
            on:click={() => dispatch('select', model)}
            class="w-full px-4 py-2 rounded-md font-medium text-sm transition-colors {selected
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}"
          >
            {selected ? '✓ Selected — Generate Question →' : 'Use this analysis'}
          </button>
        </div>
      {/if}
    </div>
  {:else if analysis.status === 'failed'}
    <div class="bg-red-50 p-4 rounded-md border border-red-200">
      <p class="text-red-800 font-medium text-sm">Error:</p>
      <p class="text-red-700 text-sm mt-1">{analysis.error}</p>
    </div>
  {:else}
    <div class="flex justify-center items-center py-6">
      <div class="text-center">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
        <p class="text-gray-500 text-sm">Generating analysis...</p>
      </div>
    </div>
  {/if}
</div>
