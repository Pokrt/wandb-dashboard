<script setup lang="ts">
const router = useRouter()
const { fetchRuns, fetchGpus } = useWandb()

// Shared filter state — survives navigation
const filters = useFilterState()

const runs = ref<any[]>([])
const gpus = ref<string[]>([])
const loading = ref(true)
const error = ref<string | null>(null)

// Shared selection state — survives navigation and synced with RunsTable
const selectedIds = useSelectionState()

async function loadRuns() {
  loading.value = true
  error.value = null
  try {
    runs.value = await fetchRuns(filters.value)
  } catch (e: any) {
    error.value = e?.data?.detail ?? e?.message ?? 'Failed to load runs'
  } finally {
    loading.value = false
  }
}

function onFilterChange() {
  // filters.value already updated via FilterBar's useFilterState binding
  loadRuns()
}

function goCompare() {
  router.push({ path: '/compare', query: { ids: selectedIds.value.join(',') } })
}

onMounted(async () => {
  try {
    gpus.value = await fetchGpus()
  } catch {}
  await loadRuns()
})
</script>

<template>
  <div class="space-y-5">
    <!-- Header row -->
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-bold text-gray-900 dark:text-gray-100 tracking-tight">Training Runs</h1>
      <div class="flex items-center gap-2">
        <!-- Compare button — shown once ≥2 runs are selected -->
        <Transition name="fade">
          <button
            v-if="selectedIds.length >= 2"
            @click="goCompare"
            class="text-sm bg-yellow-500 hover:bg-yellow-400 text-gray-950 font-semibold px-3 py-1.5 rounded transition-colors"
          >
            Compare {{ selectedIds.length }} runs →
          </button>
        </Transition>
        <button
          @click="loadRuns"
          :disabled="loading"
          class="text-sm bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 disabled:opacity-50 px-3 py-1.5 rounded border border-gray-300 dark:border-gray-700 text-gray-700 dark:text-gray-300 transition-colors"
        >
          {{ loading ? 'Loading…' : 'Refresh' }}
        </button>
      </div>
    </div>

    <!-- Filter bar -->
    <FilterBar :gpus="gpus" @change="onFilterChange" />

    <!-- Error banner -->
    <div
      v-if="error"
      class="bg-red-950 border border-red-800 rounded-lg p-4 text-red-300 text-sm"
    >
      <strong>Error:</strong> {{ error }}
    </div>

    <!-- Result count -->
    <div v-if="!loading" class="text-sm text-gray-500">
      {{ runs.length }} run{{ runs.length !== 1 ? 's' : '' }}
      <span v-if="selectedIds.length" class="ml-2 text-yellow-500">
        · {{ selectedIds.length }} selected
      </span>
    </div>

    <!-- Table -->
    <RunsTable :runs="runs" :loading="loading" />
  </div>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s, transform 0.2s;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateX(8px);
}
</style>
