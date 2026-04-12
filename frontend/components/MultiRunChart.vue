<script setup lang="ts">
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent])

const PALETTE = CHART_PALETTE

const props = defineProps<{
  metricKey: string
  runsData: Array<{ run: any; history: any[] }>
  distinctParams?: Array<{ key: string; values: any[] }>
}>()

const colorMode = useColorMode()
const isDark = computed(() => colorMode.value === 'dark')

const MAX_POINTS = 500

function downsample(arr: any[], key: string): Array<[number, number]> {
  const pairs: Array<[number, number]> = arr
    .map((d, i) => [d._step ?? i, d[key]])
    .filter(([, v]) => typeof v === 'number' && isFinite(v)) as Array<[number, number]>
  if (pairs.length <= MAX_POINTS) return pairs
  const step = pairs.length / MAX_POINTS
  return Array.from({ length: MAX_POINTS }, (_, i) => pairs[Math.round(i * step)])
}

function buildLabel(run: any, idx: number): string {
  const base = run.config?.model || run.config?.model_name || run.config?.model_type || 'GPT2'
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

function formatStep(s: number): string {
  if (s >= 1e9) return `${(s / 1e9).toFixed(1)}G`
  if (s >= 1e6) return `${(s / 1e6).toFixed(0)}M`
  if (s >= 1e3) return `${(s / 1e3).toFixed(0)}k`
  return String(s)
}

const chartOption = computed(() => {
  const allSteps = new Set<number>()
  const series: Array<{ label: string; stepMap: Map<number, number>; color: string }> = []

  props.runsData.forEach(({ run, history }, idx) => {
    const label = buildLabel(run, idx)
    const pairs = downsample(history, props.metricKey)
    const stepMap = new Map<number, number>()
    pairs.forEach(([step, val]) => {
      allSteps.add(step)
      stepMap.set(step, val)
    })
    series.push({ label, stepMap, color: PALETTE[idx % PALETTE.length] })
  })

  const sortedSteps = [...allSteps].sort((a, b) => a - b)

  return {
    backgroundColor: 'transparent',
    animation: false,
    tooltip: { trigger: 'axis', axisPointer: { type: 'cross', snap: true }, order: 'valueDesc' },
    legend: { data: series.map((s) => s.label), bottom: 0, type: 'scroll' },
    grid: { left: 10, right: 20, top: 10, bottom: 60, containLabel: true },
    xAxis: {
      type: 'category',
      data: sortedSteps.map(formatStep),
      boundaryGap: false,
      name: 'Step',
      nameLocation: 'middle',
      nameGap: 30,
    },
    yAxis: { type: 'value' },
    series: series.map(({ label, stepMap, color }) => ({
      name: label,
      type: 'line',
      smooth: false,
      symbol: 'none',
      lineStyle: { width: 1.5, color },
      itemStyle: { color },
      data: sortedSteps.map((s) => stepMap.get(s) ?? null),
      connectNulls: true,
    })),
  }
})

// ── fullscreen ────────────────────────────────────────────────────────────────
const isFullscreen = ref(false)

function openFullscreen() { isFullscreen.value = true }
function closeFullscreen() { isFullscreen.value = false }
function onKeydown(e: KeyboardEvent) { if (e.key === 'Escape') closeFullscreen() }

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
    <div class="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1">{{ metricKey }}</div>
    <!-- Fullscreen button -->
    <button
      @click="openFullscreen"
      title="Enlarge chart"
      class="absolute top-3 right-3 z-10 opacity-0 group-hover:opacity-100 transition-opacity
             bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700
             border border-gray-300 dark:border-gray-600 rounded p-1
             text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200"
    >
      <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
        <path stroke-linecap="round" stroke-linejoin="round" d="M4 8V4m0 0h4M4 4l5 5m11-5h-4m4 0v4m0-4l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5h-4m4 0v-4m0 4l-5-5" />
      </svg>
    </button>

    <ClientOnly>
      <VChart :option="chartOption" :theme="isDark ? 'dark' : ''" autoresize style="height: 300px; width: 100%;" />
    </ClientOnly>

    <!-- Fullscreen overlay via Teleport -->
    <Teleport to="body">
      <Transition name="fs">
        <div
          v-if="isFullscreen"
          class="fixed inset-0 z-50 bg-white/95 dark:bg-gray-950/95 backdrop-blur-sm flex flex-col p-6 gap-4"
          @click.self="closeFullscreen"
        >
          <div class="flex items-center justify-between shrink-0">
            <h2 class="text-gray-900 dark:text-gray-100 font-semibold text-lg">{{ metricKey }}</h2>
            <button
              @click="closeFullscreen"
              class="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-100 transition-colors
                     bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700
                     border border-gray-300 dark:border-gray-600 rounded px-3 py-1.5 text-sm"
            >
              ✕ Close (ESC)
            </button>
          </div>
          <div class="flex-1 min-h-0">
            <ClientOnly>
              <VChart :option="chartOption" :theme="isDark ? 'dark' : ''" autoresize style="height: 100%; width: 100%;" />
            </ClientOnly>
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
