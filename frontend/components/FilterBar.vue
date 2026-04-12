<script setup lang="ts">
const props = defineProps<{
  gpus: string[]
}>()

const emit = defineEmits<{
  (e: 'change', filters: Record<string, string>): void
}>()

// Use global state so filters survive navigation within the SPA session
const filters = useFilterState()

watch(filters, () => emit('change', { ...filters.value }), { deep: true })

function clear() {
  Object.assign(filters.value, { gpu: '', status: '', date_from: '', date_to: '', command_contains: '' })
}

const inputCls =
  'w-full bg-gray-100 dark:bg-gray-800 border border-gray-300 dark:border-gray-700 rounded px-2.5 py-1.5 text-sm text-gray-800 dark:text-gray-200 ' +
  'placeholder-gray-400 dark:placeholder-gray-600 focus:outline-none focus:border-yellow-500 transition-colors'
</script>

<template>
  <div class="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-4">
    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
      <!-- GPU -->
      <div>
        <label class="block text-xs text-gray-500 dark:text-gray-400 mb-1 uppercase tracking-wide">GPU</label>
        <select v-model="filters.gpu" :class="inputCls">
          <option value="">All GPUs</option>
          <option v-for="gpu in gpus" :key="gpu" :value="gpu">{{ gpu }}</option>
        </select>
      </div>

      <!-- Status -->
      <div>
        <label class="block text-xs text-gray-500 dark:text-gray-400 mb-1 uppercase tracking-wide">Status</label>
        <select v-model="filters.status" :class="inputCls">
          <option value="">All statuses</option>
          <option value="finished">Finished</option>
          <option value="running">Running</option>
          <option value="failed">Failed</option>
          <option value="crashed">Crashed</option>
        </select>
      </div>

      <!-- Date from -->
      <div>
        <label class="block text-xs text-gray-500 dark:text-gray-400 mb-1 uppercase tracking-wide">From date</label>
        <input type="date" v-model="filters.date_from" :class="inputCls" />
      </div>

      <!-- Date to -->
      <div>
        <label class="block text-xs text-gray-500 dark:text-gray-400 mb-1 uppercase tracking-wide">To date</label>
        <input type="date" v-model="filters.date_to" :class="inputCls" />
      </div>

      <!-- Command search -->
      <div>
        <label class="block text-xs text-gray-500 dark:text-gray-400 mb-1 uppercase tracking-wide">Command contains</label>
        <input
          type="text"
          v-model="filters.command_contains"
          placeholder="e.g. --window_size 32"
          :class="inputCls"
        />
      </div>
    </div>

    <!-- Active filter summary + clear -->
    <div
      v-if="Object.values(filters).some(Boolean)"
      class="mt-3 flex items-center gap-2 flex-wrap"
    >
      <span class="text-xs text-gray-500 dark:text-gray-500">Active:</span>
      <template v-for="(val, key) in filters" :key="key">
        <span
          v-if="val"
          class="bg-yellow-900/40 text-yellow-300 border border-yellow-800 text-xs px-2 py-0.5 rounded"
        >
          {{ key.replace('_', ' ') }}: {{ val }}
        </span>
      </template>
      <button
        @click="clear"
        class="text-xs text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 underline transition-colors"
      >
        Clear all
      </button>
    </div>
  </div>
</template>
