<script setup lang="ts">
/**
 * MultiRunChart
 *
 * Props:
 *   metricKey  – the metric to plot (e.g. "val_loss")
 *   runsData   – array of { run, history } objects
 *
 * Renders one Chart.js Line chart with one dataset per run.
 */
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend)

// Shared colour palette
const PALETTE = CHART_PALETTE

const props = defineProps<{
  metricKey: string
  runsData: Array<{ run: any; history: any[] }>
  distinctParams?: Array<{ key: string; values: any[] }>
}>()

// Down-sample long series to keep the chart responsive
const MAX_POINTS = 500

function downsample(arr: any[], key: string): Array<[number, number]> {
  const pairs: Array<[number, number]> = arr
    .map((d, i) => [d._step ?? i, d[key]])
    .filter(([, v]) => typeof v === 'number' && isFinite(v)) as Array<[number, number]>

  if (pairs.length <= MAX_POINTS) return pairs

  const step = pairs.length / MAX_POINTS
  return Array.from({ length: MAX_POINTS }, (_, i) => pairs[Math.round(i * step)])
}

// Build a short human-readable label for a run:
//   base model name (from config) + each differing param's value
function buildLabel(run: any, idx: number): string {
  const base =
    run.config?.model ||
    run.config?.model_name ||
    run.config?.model_type ||
    'GPT2'
  const params = props.distinctParams
  if (!params?.length) return base
  const suffix = params
    .map((p) => {
      const val = p.values[idx]
      return val !== null && val !== undefined ? `${p.key}=${val}` : null
    })
    .filter(Boolean)
    .join(' ')
  return suffix ? `${base} ${suffix}` : base
}

const chartData = computed(() => {
  const allSteps = new Set<number>()
  // Use an array (not a Map keyed by label) to avoid collisions when labels are identical
  const series: Array<{ label: string; stepMap: Map<number, number> }> = []

  props.runsData.forEach(({ run, history }, idx) => {
    const label = buildLabel(run, idx)
    const pairs = downsample(history, props.metricKey)
    const stepMap = new Map<number, number>()
    pairs.forEach(([step, val]) => {
      allSteps.add(step)
      stepMap.set(step, val)
    })
    series.push({ label, stepMap })
  })

  const sortedSteps = [...allSteps].sort((a, b) => a - b)

  const datasets = series.map(({ label, stepMap }, i) => ({
    label,
    data: sortedSteps.map((s) => stepMap.get(s) ?? null),
    borderColor: PALETTE[i % PALETTE.length],
    backgroundColor: 'transparent',
    borderWidth: 1.5,
    pointRadius: 0,
    spanGaps: true,
    tension: 0.15,
  }))

  return { labels: sortedSteps.map(formatStep), datasets }
})

function formatStep(s: number): string {
  if (s >= 1e9) return `${(s / 1e9).toFixed(1)}G`
  if (s >= 1e6) return `${(s / 1e6).toFixed(0)}M`
  if (s >= 1e3) return `${(s / 1e3).toFixed(0)}k`
  return String(s)
}

// Sort tooltip entries so the highest value (top line) appears first
const tooltipCallbacks = {
  itemSort: (a: any, b: any) =>
    ((b.raw as number) ?? -Infinity) - ((a.raw as number) ?? -Infinity),
}

const { isDark } = useColorMode()

function buildOptions(extra: Record<string, any> = {}) {
  const dark = isDark.value
  const textColor = dark ? '#d1d5db' : '#374151'
  const titleColor = dark ? '#f3f4f6' : '#111827'
  const gridColor = dark ? '#1f2937' : '#e5e7eb'
  const tooltipBg = dark ? '#1f2937' : '#ffffff'
  const tooltipTitle = dark ? '#f3f4f6' : '#111827'
  const tooltipBody = dark ? '#d1d5db' : '#374151'
  return {
    responsive: true,
    animation: false as const,
    interaction: { mode: 'index' as const, intersect: false },
    plugins: {
      legend: {
        position: 'top' as const,
        labels: { color: textColor, boxWidth: 12, font: { size: 11 } },
      },
      title: {
        display: true,
        text: props.metricKey,
        color: titleColor,
        font: { size: 14, weight: 'bold' as const },
      },
      tooltip: {
        backgroundColor: tooltipBg,
        titleColor: tooltipTitle,
        bodyColor: tooltipBody,
        borderColor: dark ? '#374151' : '#d1d5db',
        borderWidth: 1,
        // Sort entries so the run with the highest value (top line) appears first
        itemSort: (a: any, b: any) =>
          ((b.raw as number) ?? -Infinity) - ((a.raw as number) ?? -Infinity),
      },
    },
    scales: {
      x: {
        ticks: { color: textColor, maxTicksLimit: 10 },
        grid: { color: gridColor },
        title: { display: true, text: 'Step', color: textColor },
      },
      y: {
        ticks: { color: textColor },
        grid: { color: gridColor },
      },
    },
    ...extra,
  }
}

const chartOptions = computed(() => buildOptions())
const fullscreenOptions = computed(() => buildOptions({ maintainAspectRatio: false }))

// ── fullscreen ────────────────────────────────────────────────────────────────
const isFullscreen = ref(false)

function openFullscreen() {
  isFullscreen.value = true
}

function closeFullscreen() {
  isFullscreen.value = false
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape') closeFullscreen()
}

watch(isFullscreen, (val) => {
  if (val) {
    window.addEventListener('keydown', onKeydown)
    document.body.style.overflow = 'hidden'
  } else {
    window.removeEventListener('keydown', onKeydown)
    document.body.style.overflow = ''
  }
})

onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown)
  document.body.style.overflow = ''
})
</script>

<template>
  <div class="bg-white dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-800 p-4 relative group">
    <!-- Fullscreen button -->
    <button
      @click="openFullscreen"
      title="Enlarge chart"
      class="absolute top-3 right-3 z-10 opacity-0 group-hover:opacity-100 transition-opacity
             bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded p-1 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200"
    >
      <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
        <path stroke-linecap="round" stroke-linejoin="round" d="M4 8V4m0 0h4M4 4l5 5m11-5h-4m4 0v4m0-4l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5h-4m4 0v-4m0 4l-5-5" />
      </svg>
    </button>

    <Line :data="chartData" :options="chartOptions" />

    <!-- Fullscreen overlay via Teleport -->
    <Teleport to="body">
      <Transition name="fs">
        <div
          v-if="isFullscreen"
          class="fixed inset-0 z-50 bg-white/95 dark:bg-gray-950/95 backdrop-blur-sm flex flex-col p-6 gap-4"
          @click.self="closeFullscreen"
        >
          <!-- Header bar -->
          <div class="flex items-center justify-between shrink-0">
            <h2 class="text-gray-900 dark:text-gray-100 font-semibold text-lg">{{ metricKey }}</h2>
            <button
              @click="closeFullscreen"
              class="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-100 transition-colors bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700
                     border border-gray-300 dark:border-gray-600 rounded px-3 py-1.5 text-sm"
            >
              ✕ Close (ESC)
            </button>
          </div>
          <!-- Chart fills remaining height -->
          <div class="flex-1 min-h-0">
            <Line :data="chartData" :options="fullscreenOptions" style="height: 100%; width: 100%;" />
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
.fs-enter-active,
.fs-leave-active {
  transition: opacity 0.15s;
}
.fs-enter-from,
.fs-leave-to {
  opacity: 0;
}
</style>
