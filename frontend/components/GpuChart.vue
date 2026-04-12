<script setup lang="ts">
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

const COLORS = ['#facc15', '#60a5fa', '#34d399', '#f87171']

const props = defineProps<{
  data: Record<string, any>[]
}>()

// W&B logs GPU utilisation under keys like "system/gpu.0.gpu"
const gpuKeys = computed(() => {
  if (!props.data.length) return []
  return Object.keys(props.data[0]).filter((k) => /^system\/gpu\.\d+\.gpu$/.test(k))
})

const labels = computed(() =>
  props.data.map((d) => {
    if (d._runtime != null) {
      const mins = Math.round((d._runtime as number) / 60)
      return `${mins}m`
    }
    return ''
  }),
)

const chartData = computed(() => ({
  labels: labels.value,
  datasets: gpuKeys.value.map((key, i) => {
    const gpuIndex = key.match(/gpu\.(\d+)/)?.[1] ?? i
    return {
      label: `GPU ${gpuIndex} util %`,
      data: props.data.map((d) => (typeof d[key] === 'number' ? d[key] : null)),
      borderColor: COLORS[i % COLORS.length],
      backgroundColor: 'transparent',
      borderWidth: 2,
      pointRadius: 1,
      spanGaps: true,
      tension: 0.25,
    }
  }),
}))

const chartOptions = {
  responsive: true,
  animation: false as const,
  interaction: { mode: 'index' as const, intersect: false },
  plugins: {
    legend: { labels: { color: '#d1d5db', boxWidth: 12 } },
    title: {
      display: true,
      text: 'GPU Utilisation',
      color: '#d1d5db',
      font: { size: 14 },
    },
    tooltip: { backgroundColor: '#1f2937', titleColor: '#f3f4f6', bodyColor: '#d1d5db' },
  },
  scales: {
    x: {
      ticks: { color: '#9ca3af', maxTicksLimit: 12 },
      grid: { color: '#1f2937' },
      title: { display: true, text: 'Time', color: '#9ca3af' },
    },
    y: {
      min: 0,
      max: 100,
      ticks: {
        color: '#9ca3af',
        callback: (v: string | number) => `${v}%`,
      },
      grid: { color: '#1f2937' },
      title: { display: true, text: 'Utilisation %', color: '#9ca3af' },
    },
  },
}
</script>

<template>
  <div class="bg-gray-900 rounded-lg border border-gray-800 p-4">
    <div v-if="!data.length" class="text-gray-500 text-center py-10">
      No system metrics available for this run.
    </div>
    <div v-else-if="!gpuKeys.length" class="text-gray-500 text-center py-10">
      No GPU utilisation data found. W&B logs this under
      <code class="text-xs bg-gray-800 px-1 rounded">system/gpu.N.gpu</code> keys.
    </div>
    <Line v-else :data="chartData" :options="chartOptions" />
  </div>
</template>
