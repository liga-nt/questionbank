<script>
  export let selectedModels = [];
  export let onGenerate = () => {};
  export let loading = false;

  const models = [
    {
      id: 'claude',
      name: 'Claude Sonnet 4.5',
      description: 'Anthropic\'s latest reasoning model',
      color: 'purple'
    },
    {
      id: 'openai',
      name: 'GPT 4.1 ',
      description: 'OpenAI\'s advanced language model',
      color: 'blue'
    },
    {
      id: 'deepseek',
      name: 'DeepSeek Reasoner',
      description: 'DeepSeek\'s reasoning-focused model',
      color: 'indigo'
    }
  ];

  function toggleModel(modelId) {
    if (selectedModels.includes(modelId)) {
      selectedModels = selectedModels.filter(m => m !== modelId);
    } else {
      selectedModels = [...selectedModels, modelId];
    }
  }
</script>

<div class="bg-white shadow-md rounded-lg p-6 mb-6">
  <h3 class="text-lg font-semibold text-gray-900 mb-4">Select AI Models for Analysis</h3>

  <div class="space-y-3 mb-6">
    {#each models as model}
      <label
        class="flex items-start p-4 rounded-lg border-2 cursor-pointer transition-all {selectedModels.includes(
          model.id
        )
          ? `border-${model.color}-500 bg-${model.color}-50`
          : 'border-gray-200 hover:border-gray-300 bg-white'}"
      >
        <input
          type="checkbox"
          checked={selectedModels.includes(model.id)}
          on:change={() => toggleModel(model.id)}
          class="mt-1 h-5 w-5 rounded border-gray-300 text-{model.color}-600 focus:ring-{model.color}-500"
        />
        <div class="ml-3 flex-1">
          <div class="font-medium text-gray-900">{model.name}</div>
          <div class="text-sm text-gray-600">{model.description}</div>
        </div>
      </label>
    {/each}
  </div>

  <button
    on:click={onGenerate}
    disabled={selectedModels.length === 0 || loading}
    class="w-full px-6 py-3 rounded-lg font-medium text-white transition-colors {selectedModels.length ===
      0 || loading
      ? 'bg-gray-300 cursor-not-allowed'
      : 'bg-blue-600 hover:bg-blue-700'}"
  >
    {#if loading}
      <span class="flex items-center justify-center">
        <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        Generating Analysis...
      </span>
    {:else}
      Generate AI Analysis
      {#if selectedModels.length > 0}
        ({selectedModels.length} model{selectedModels.length > 1 ? 's' : ''})
      {/if}
    {/if}
  </button>

  {#if selectedModels.length === 0}
    <p class="mt-2 text-sm text-gray-500 text-center">
      Select at least one model to generate analysis
    </p>
  {/if}
</div>
