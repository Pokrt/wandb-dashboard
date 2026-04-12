<script setup lang="ts">
const PALETTE = CHART_PALETTE

const route = useRoute()
const { fetchRuns } = useWandb()

// IDs come from query string: /compare?ids=abc,def,ghi
const runIds = computed<string[]>(() => {
  const raw = route.query.ids as string | undefined
  return raw ? raw.split(',').map((s) => s.trim()).filter(Boolean) : []
})

// ── data fetching ─────────────────────────────────────────────────────────────
const allRuns = ref<any[]>([])
const historiesMap = ref<Record<string, any[]>>({})
const loading = ref(true)
const error = ref<string | null>(null)

onMounted(async () => {
  if (!runIds.value.length) {
    loading.value = false
    return
  }

  try {
    // Fetch run metadata (display_name etc.) + all histories in parallel
    const [runs, histories] = await Promise.all([
      fetchRuns(),
      $fetch<Record<string, any[]>>(`/api/runs/compare/metrics?ids=${runIds.value.join(',')}`),
    ])

    allRuns.value = runs.filter((r: any) => runIds.value.includes(r.id))
    historiesMap.value = histories
  } catch (e: any) {
    error.value = e?.data?.detail ?? e?.message ?? 'Failed to load comparison data'
  } finally {
    loading.value = false
  }
})

// ── build runsData: [{run, history}] for MultiRunChart ───────────────────────
const runsData = computed(() =>
  allRuns.value.map((run) => ({
    run,
    history: historiesMap.value[run.id] ?? [],
  })),
)

// ── discover all numeric metric keys present in any run ──────────────────────
const metricKeys = computed<string[]>(() => {
  const keys = new Set<string>()
  Object.values(historiesMap.value).forEach((rows) => {
    rows.slice(0, 3).forEach((row) => {
      Object.keys(row).forEach((k) => {
        if (!k.startsWith('_') && typeof row[k] === 'number') keys.add(k)
      })
    })
  })
  // Sort: put "loss" keys first, then alphabetically
  return [...keys].sort((a, b) => {
    const aLoss = a.toLowerCase().includes('loss')
    const bLoss = b.toLowerCase().includes('loss')
    if (aLoss && !bLoss) return -1
    if (!aLoss && bLoss) return 1
    return a.localeCompare(b)
  })
})

// ── training speed comparison ─────────────────────────────────────────────────
const speedRows = computed(() => {
  const withDuration = allRuns.value
    .map((run) => ({ run, secs: run.duration_secs as number | null }))
    .filter((r) => r.secs != null && r.secs > 0)
    .sort((a, b) => a.secs! - b.secs!)

  if (!withDuration.length) return []

  const fastest = withDuration[0].secs!
  return withDuration.map((r, i) => ({
    run: r.run,
    secs: r.secs!,
    ratio: r.secs! / fastest,
    isFastest: i === 0,
    barPct: Math.round((fastest / r.secs!) * 100),
  }))
})

function fmtDuration(secs: number): string {
  const h = Math.floor(secs / 3600)
  const m = Math.floor((secs % 3600) / 60)
  const s = Math.floor(secs % 60)
  if (h > 0) return `${h}h ${m}m`
  if (m > 0) return `${m}m ${s}s`
  return `${s}s`
}

// ── discover hyperparameters that differ across runs ──────────────────────────
const distinctParams = computed(() => {
  if (allRuns.value.length < 2) return []

  const allKeys = new Set<string>()
  allRuns.value.forEach((run) => Object.keys(run.config || {}).forEach((k) => allKeys.add(k)))

  const result: Array<{ key: string; values: any[] }> = []
  allKeys.forEach((key) => {
    if (key.startsWith('_')) return
    const values = allRuns.value.map((run) => run.config?.[key] ?? null)
    const serialised = values.map((v) => JSON.stringify(v))
    const unique = new Set(serialised)
    if (unique.size > 1) result.push({ key, values })
  })

  return result.sort((a, b) => a.key.localeCompare(b.key))
})

// ── short human-readable label (mirrors MultiRunChart's buildLabel) ───────────
function buildRunLabel(run: any, idx: number): string {
  const base =
    run.config?.model ||
    run.config?.model_name ||
    run.config?.model_type ||
    'GPT2'
  if (!distinctParams.value.length) return base
  const suffix = distinctParams.value
    .map((p) => {
      const val = p.values[idx]
      return val !== null && val !== undefined ? `${p.key}=${val}` : null
    })
    .filter(Boolean)
    .join(' ')
  return suffix ? `${base} ${suffix}` : base
}

function fmtDate(iso: string | null | undefined): string {
  if (!iso) return ''
  const d = new Date(iso)
  return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: '2-digit' })
}

// ── active metric filter ──────────────────────────────────────────────────────
const shownKeys = ref<Set<string>>(new Set())
const activeKeys = computed(() =>
  shownKeys.value.size ? metricKeys.value.filter((k) => shownKeys.value.has(k)) : metricKeys.value,
)

function toggleKey(key: string) {
  if (shownKeys.value.has(key)) {
    shownKeys.value.delete(key)
  } else {
    shownKeys.value.add(key)
  }
  shownKeys.value = new Set(shownKeys.value)
}
</script>

<template>
  <div class="space-y-6">
    <!-- Back -->
    <NuxtLink to="/" class="text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200 text-sm transition-colors">
      ← Back to runs
    </NuxtLink>

    <!-- Header -->
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-gray-900 dark:text-gray-100 tracking-tight">Compare Runs</h1>
        <p class="text-gray-500 text-sm mt-0.5">{{ runIds.length }} runs selected</p>
      </div>
    </div>

    <!-- No IDs -->
    <div v-if="!runIds.length" class="text-gray-500 py-16 text-center">
      No runs selected. Go back and tick the checkboxes next to the runs you want to compare.
    </div>

    <div v-else-if="loading" class="text-gray-500 py-16 text-center">Loading histories…</div>

    <div
      v-else-if="error"
      class="bg-red-950 border border-red-800 rounded-lg p-4 text-red-300 text-sm"
    >
      <strong>Error:</strong> {{ error }}
    </div>

    <template v-else>
      <!-- Run legend pills -->
      <div class="flex flex-wrap gap-2">
        <span
          v-for="(run, i) in allRuns"
          :key="run.id"
          class="inline-flex flex-col px-2.5 py-1 rounded-lg border bg-gray-800"
          :style="{ borderColor: PALETTE[i % PALETTE.length] + '55' }"
        >
          <span class="text-xs font-medium" :style="{ color: PALETTE[i % PALETTE.length] }">
            {{ buildRunLabel(run, i) }}
          </span>
          <span class="text-[10px] text-gray-600 font-mono">{{ fmtDate(run.created_at) }}</span>
        </span>
      </div>

      <!-- Distinct hyperparameters table -->
      <div
        v-if="distinctParams.length"
        class="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg overflow-hidden"
      >
        <div class="px-4 py-2.5 border-b border-gray-200 dark:border-gray-800 flex items-center justify-between">
          <span class="text-sm font-medium text-gray-700 dark:text-gray-300">Differing Hyperparameters</span>
          <span class="text-xs text-gray-500">{{ distinctParams.length }} params differ</span>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead class="bg-gray-100 dark:bg-gray-800/50">
              <tr>
                <th class="text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wide px-4 py-2 w-48">
                  Parameter
                </th>
                <th
                  v-for="(run, i) in allRuns"
                  :key="run.id"
                  class="text-left px-4 py-2"
                >
                  <div class="text-xs font-semibold" :style="{ color: PALETTE[i % PALETTE.length] }">
                    {{ buildRunLabel(run, i) }}
                  </div>
                  <div class="text-[10px] text-gray-600 font-mono">{{ fmtDate(run.created_at) }}</div>
                </th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100 dark:divide-gray-800">
              <tr
                v-for="param in distinctParams"
                :key="param.key"
                class="hover:bg-gray-50 dark:hover:bg-gray-800/30 transition-colors"
              >
                <td class="px-4 py-2 text-gray-500 dark:text-gray-400 font-mono text-xs whitespace-nowrap">
                  {{ param.key }}
                </td>
                <td
                  v-for="(val, i) in param.values"
                  :key="i"
                  class="px-4 py-2 font-mono text-xs"
                  :style="val !== null ? { color: PALETTE[i % PALETTE.length] } : {}"
                  :class="val === null ? 'text-gray-600 italic' : ''"
                >
                  {{ val === null ? '—' : JSON.stringify(val) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Training speed comparison -->
      <div
        v-if="speedRows.length"
        class="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg overflow-hidden"
      >
        <div class="px-4 py-2.5 border-b border-gray-200 dark:border-gray-800">
          <span class="text-sm font-medium text-gray-700 dark:text-gray-300">Training Speed</span>
        </div>
        <div class="p-4 space-y-3">
          <div
            v-for="(row, i) in speedRows"
            :key="row.run.id"
            class="flex items-center gap-3"
          >
            <!-- Run label -->
            <div class="w-48 shrink-0">
              <div
                class="text-xs font-medium truncate"
                :style="{ color: PALETTE[allRuns.findIndex(r => r.id === row.run.id) % PALETTE.length] }"
              >
                {{ buildRunLabel(row.run, allRuns.findIndex(r => r.id === row.run.id)) }}
              </div>
              <div class="text-[10px] text-gray-600 font-mono">
                {{ fmtDate(row.run.created_at) }} · {{ fmtDuration(row.secs) }}
              </div>
            </div>
            <!-- Bar -->
            <div class="flex-1 h-5 bg-gray-200 dark:bg-gray-800 rounded overflow-hidden">
              <div
                class="h-full rounded transition-all duration-500"
                :style="{
                  width: `${row.barPct}%`,
                  backgroundColor: PALETTE[allRuns.findIndex(r => r.id === row.run.id) % PALETTE.length],
                  opacity: '0.7',
                }"
              />
            </div>
            <!-- Badge -->
            <div class="w-28 shrink-0 text-right">
              <span
                v-if="row.isFastest"
                class="text-xs bg-green-900/50 border border-green-800 text-green-300 px-2 py-0.5 rounded"
              >
                fastest
              </span>
              <span v-else class="text-xs text-gray-400">
                {{ row.ratio.toFixed(2) }}× slower
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Metric selector -->
      <div v-if="metricKeys.length > 1" class="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-3">
        <div class="text-xs text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-2">
          Show metrics
          <button
            @click="shownKeys = new Set()"
            class="ml-2 text-gray-400 dark:text-gray-600 hover:text-gray-700 dark:hover:text-gray-300 underline transition-colors"
          >
            All
          </button>
        </div>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="key in metricKeys"
            :key="key"
            @click="toggleKey(key)"
            :class="[
              'text-xs px-2.5 py-1 rounded border transition-colors',
              !shownKeys.size || shownKeys.has(key)
                ? 'bg-yellow-100 dark:bg-yellow-900/40 border-yellow-400 dark:border-yellow-700 text-yellow-700 dark:text-yellow-300'
                : 'bg-gray-100 dark:bg-gray-800 border-gray-300 dark:border-gray-700 text-gray-500',
            ]"
          >
            {{ key }}
          </button>
        </div>
      </div>

      <!-- Charts grid — one per metric key -->
      <div v-if="!activeKeys.length" class="text-gray-500 text-center py-10">
        No numeric metrics found in the selected runs.
      </div>
      <div v-else class="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <MultiRunChart
          v-for="key in activeKeys"
          :key="key"
          :metric-key="key"
          :runs-data="runsData"
          :distinct-params="distinctParams"
        />
      </div>
    </template>
  </div>
</template>
