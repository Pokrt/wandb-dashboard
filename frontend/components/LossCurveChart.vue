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

const COLORS = ['#facc15', '#60a5fa', '#34d399', '#f87171', '#a78bfa', '#fb923c']

const props = defineProps<{
  data: Record<string, any>[]
}>()

// All numeric metric keys that contain "loss" (case-insensitive), excluding internal _ fields
const lossKeys = computed(() => {
  if (!props.data.length) return []
  const sample = props.data.find(() => true)!
  return Object.keys(sample).filter(
    (k) =>
      !k.startsWith('_') &&
      k.toLowerCase().includes('loss') &&
      props.data.some((d) => typeof d[k] === 'number'),
  )
})

// All other numeric metrics (non-loss) for the secondary dataset
const otherKeys = computed(() => {
  if (!props.data.length) return []
  const sample = props.data[0]
  return Object.keys(sample).filter(
    (k) =>
      !k.startsWith('_') &&
      !k.toLowerCase().includes('loss') &&
      props.data.some((d) => typeof d[k] === 'number'),
  )
})

const visibleKeys = computed(() => (lossKeys.value.length ? lossKeys.value : otherKeys.value.slice(0, 6)))

const chartData = computed(() => ({
  labels: props.data.map((d, i) => d._step ?? i),
  datasets: visibleKeys.value.map((key, i) => ({
    label: key,
    data: props.data.map((d) => (typeof d[key] === 'number' ? d[key] : null)),
    borderColor: COLORS[i % COLORS.length],
    backgroundColor: 'transparent',
    borderWidth: 2,
    pointRadius: 1,
    spanGaps: true,
    tension: 0.25,
  })),
}))

const chartOptions = {
  responsive: true,
  animation: false as const,
  interaction: { mode: 'index' as const, intersect: false },
  plugins: {
    legend: { labels: { color: '#d1d5db', boxWidth: 12 } },
    title: {
      display: true,
      text: lossKeys.value.length ? 'Loss Curves' : 'Metrics',
      color: '#d1d5db',
      font: { size: 14 },
    },
    tooltip: { backgroundColor: '#1f2937', titleColor: '#f3f4f6', bodyColor: '#d1d5db' },
  },
  scales: {
    x: {
      ticks: { color: '#9ca3af', maxTicksLimit: 12 },
      grid: { color: '#1f2937' },
      title: { display: true, text: 'Step', color: '#9ca3af' },
    },
    y: {
      ticks: { color: '#9ca3af' },
      grid: { color: '#1f2937' },
      title: { display: true, text: 'Value', color: '#9ca3af' },
    },
  },
}
</script>

<template>
  <div class="bg-gray-900 rounded-lg border border-gray-800 p-4">
    <div v-if="!data.length" class="text-gray-500 text-center py-10">
      No training history available for this run.
    </div>
    <div v-else-if="!visibleKeys.length" class="text-gray-500 text-center py-10">
      No numeric metrics found in history.
    </div>
    <Line v-else :data="chartData" :options="chartOptions" />
  </div>
</template>
