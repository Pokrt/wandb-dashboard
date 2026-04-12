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

const { isDark } = useColorMode()

const chartOptions = computed(() => {
  const dark = isDark.value
  const textColor = dark ? '#d1d5db' : '#374151'
  const gridColor = dark ? '#1f2937' : '#e5e7eb'
  return {
    responsive: true,
    animation: false as const,
    interaction: { mode: 'index' as const, intersect: false },
    plugins: {
      legend: { labels: { color: textColor, boxWidth: 12 } },
      title: {
        display: true,
        text: lossKeys.value.length ? 'Loss Curves' : 'Metrics',
        color: textColor,
        font: { size: 14 },
      },
      tooltip: {
        backgroundColor: dark ? '#1f2937' : '#ffffff',
        titleColor: dark ? '#f3f4f6' : '#111827',
        bodyColor: textColor,
        borderColor: dark ? '#374151' : '#d1d5db',
        borderWidth: 1,
      },
    },
    scales: {
      x: {
        ticks: { color: textColor, maxTicksLimit: 12 },
        grid: { color: gridColor },
        title: { display: true, text: 'Step', color: textColor },
      },
      y: {
        ticks: { color: textColor },
        grid: { color: gridColor },
        title: { display: true, text: 'Value', color: textColor },
      },
    },
  }
})
</script>

<template>
  <div class="bg-white dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-800 p-4">
    <div v-if="!data.length" class="text-gray-500 text-center py-10">
      No training history available for this run.
    </div>
    <div v-else-if="!visibleKeys.length" class="text-gray-500 text-center py-10">
      No numeric metrics found in history.
    </div>
    <Line v-else :data="chartData" :options="chartOptions" />
  </div>
</template>
