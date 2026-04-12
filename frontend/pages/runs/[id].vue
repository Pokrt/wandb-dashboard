<script setup lang="ts">
const route = useRoute()
const { fetchRun, fetchMetrics, fetchSystemMetrics } = useWandb()

const runId = route.params.id as string

const run = ref<any>(null)
const metrics = ref<any[]>([])
const systemMetrics = ref<any[]>([])
const loading = ref(true)
const error = ref<string | null>(null)

onMounted(async () => {
  loading.value = true
  error.value = null
  try {
    const [runData, hist, sys] = await Promise.all([
      fetchRun(runId),
      fetchMetrics(runId),
      fetchSystemMetrics(runId),
    ])
    run.value = runData
    metrics.value = hist
    systemMetrics.value = sys
  } catch (e: any) {
    error.value = e?.data?.detail ?? e?.message ?? 'Failed to load run'
  } finally {
    loading.value = false
  }
})

function formatDuration(secs: number | null) {
  if (!secs) return '—'
  const h = Math.floor(secs / 3600)
  const m = Math.floor((secs % 3600) / 60)
  const s = Math.floor(secs % 60)
  if (h > 0) return `${h}h ${m}m`
  if (m > 0) return `${m}m ${s}s`
  return `${s}s`
}

const statusCls = computed(() =>
  (
    {
      finished: 'bg-green-100 text-green-700 border-green-300',
      running: 'bg-blue-100 text-blue-700 border-blue-300',
      failed: 'bg-red-100 text-red-700 border-red-300',
      crashed: 'bg-orange-100 text-orange-700 border-orange-300',
    } as Record<string, string>
  )[run.value?.state] ?? 'bg-gray-100 text-gray-500 border-gray-300',
)
</script>

<template>
  <div>
    <!-- Back link -->
    <div class="mb-5">
      <NuxtLink to="/" class="text-gray-500 hover:text-gray-700 text-sm transition-colors">
        ← Back to runs
      </NuxtLink>
    </div>

    <div v-if="loading" class="text-gray-500 py-16 text-center">Loading run details…</div>
    <div
      v-else-if="error"
      class="bg-red-50 border border-red-300 rounded-lg p-4 text-red-700 text-sm"
    >
      <strong>Error:</strong> {{ error }}
    </div>
    <div v-else-if="!run" class="text-gray-500 py-16 text-center">Run not found.</div>

    <div v-else class="space-y-6">
      <!-- ── Run header ─────────────────────────────────────────────────── -->
      <div class="bg-white border border-gray-200 rounded-lg p-5 space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 class="text-xl font-bold text-gray-900">{{ run.display_name || run.name }}</h1>
            <div class="text-sm text-gray-500 font-mono mt-0.5">{{ run.id }}</div>
          </div>
          <div class="flex items-center gap-3">
            <span :class="['border text-sm font-medium px-2.5 py-1 rounded', statusCls]">
              {{ run.state }}
            </span>
            <a
              v-if="run.url"
              :href="run.url"
              target="_blank"
              rel="noopener noreferrer"
              class="text-sm text-yellow-400 hover:text-yellow-300 border border-yellow-800 px-2.5 py-1 rounded transition-colors"
            >
              Open in W&amp;B ↗
            </a>
          </div>
        </div>

        <!-- Meta grid -->
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div>
            <div class="text-gray-500 text-xs uppercase tracking-wide">GPU</div>
            <div class="text-gray-700 mt-0.5">{{ run.gpu || '—' }}</div>
          </div>
          <div>
            <div class="text-gray-500 text-xs uppercase tracking-wide">Duration</div>
            <div class="text-gray-700 mt-0.5">{{ formatDuration(run.duration_secs) }}</div>
          </div>
          <div>
            <div class="text-gray-500 text-xs uppercase tracking-wide">Created</div>
            <div class="text-gray-700 mt-0.5">
            </div>
          </div>
          <div>
            <div class="text-gray-500 text-xs uppercase tracking-wide">Tags</div>
            <div class="flex flex-wrap gap-1 mt-0.5">
              <span
                v-for="tag in run.tags"
                :key="tag"
                  class="bg-gray-100 text-gray-700 text-xs px-1.5 py-0.5 rounded border border-gray-300"
              >
                {{ tag }}
              </span>
              <span v-if="!run.tags?.length" class="text-gray-600 text-sm">—</span>
            </div>
          </div>
        </div>

        <!-- Command -->
        <div v-if="run.command">
          <div class="text-gray-500 text-xs uppercase tracking-wide mb-1">Command</div>
          <code class="block bg-gray-100 rounded p-3 text-green-700 text-xs font-mono overflow-x-auto whitespace-pre-wrap break-all">{{
            run.command
          }}</code>
        </div>
      </div>

      <!-- ── Config ─────────────────────────────────────────────────────── -->
      <details class="bg-white border border-gray-200 rounded-lg group">
        <summary
          class="px-5 py-3 cursor-pointer text-gray-700 font-medium select-none flex items-center gap-2"
        >
          Config
          <span class="text-gray-500 text-sm font-normal"
            >({{ Object.keys(run.config).length }} keys)</span
          >
        </summary>
        <div class="px-5 pb-4 grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
          <div
            v-for="(val, key) in run.config"
            :key="key"
            class="bg-gray-50 rounded p-2 border border-gray-200"
          >
            <div class="text-gray-500 text-xs truncate">{{ key }}</div>
            <div class="text-gray-700 text-sm mt-0.5 truncate font-mono" :title="String(val)">
              {{ val }}
            </div>
          </div>
        </div>
      </details>

      <!-- ── Summary Metrics ────────────────────────────────────────────── -->
      <details open class="bg-white border border-gray-200 rounded-lg">
        <summary
          class="px-5 py-3 cursor-pointer text-gray-700 font-medium select-none flex items-center gap-2"
        >
          Summary Metrics
          <span class="text-gray-500 text-sm font-normal"
            >({{ Object.keys(run.summary).length }} keys)</span
          >
        </summary>
        <div class="px-5 pb-4 grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
          <div
            v-for="(val, key) in run.summary"
            :key="key"
            class="bg-gray-50 rounded p-2 border border-gray-200"
          >
            <div class="text-gray-500 text-xs truncate">{{ key }}</div>
            <div class="text-gray-700 text-sm font-mono mt-0.5">
              {{ typeof val === 'number' ? val.toFixed(6) : val ?? '—' }}
            </div>
          </div>
          <div
            v-if="!Object.keys(run.summary).length"
            class="col-span-full text-gray-600 text-sm"
          >
            No summary metrics logged.
          </div>
        </div>
      </details>

      <!-- ── Loss Curves ─────────────────────────────────────────────────── -->
      <div>
        <h2 class="text-lg font-semibold text-gray-800 mb-3">Loss Curves</h2>
        <LossCurveChart :data="metrics" />
      </div>

      <!-- ── GPU Utilisation ─────────────────────────────────────────────── -->
      <div>
        <h2 class="text-lg font-semibold text-gray-800 mb-3">GPU Utilisation</h2>
        <GpuChart :data="systemMetrics" />
      </div>
    </div>
  </div>
</template>
