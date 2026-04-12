<script setup lang="ts">
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent])

const COLORS = ['#facc15', '#60a5fa', '#34d399', '#f87171', '#a78bfa', '#fb923c']

const props = defineProps<{ data: Record<string, any>[] }>()

const colorMode = useColorMode()
const isDark = computed(() => colorMode.value === 'dark')

const lossKeys = computed(() => {
  if (!props.data.length) return []
  const sample = props.data[0]
  return Object.keys(sample).filter(
    (k) => !k.startsWith('_') && k.toLowerCase().includes('loss') && props.data.some((d) => typeof d[k] === 'number'),
  )
})

const otherKeys = computed(() => {
  if (!props.data.length) return []
  const sample = props.data[0]
  return Object.keys(sample).filter(
    (k) => !k.startsWith('_') && !k.toLowerCase().includes('loss') && props.data.some((d) => typeof d[k] === 'number'),
  )
})

const visibleKeys = computed(() => (lossKeys.value.length ? lossKeys.value : otherKeys.value.slice(0, 6)))

const chartOption = computed(() => {
  const steps = props.data.map((d, i) => d._step ?? i)
  return {
    backgroundColor: 'transparent',
    animation: false,
    tooltip: { trigger: 'axis', order: 'valueDesc' },
    legend: { data: visibleKeys.value, bottom: 0, type: 'scroll' },
    grid: { left: 10, right: 20, top: 10, bottom: 60, containLabel: true },
    xAxis: {
      type: 'category',
      data: steps,
      boundaryGap: false,
      name: 'Step',
      nameLocation: 'middle',
      nameGap: 30,
    },
    yAxis: { type: 'value', name: 'Value', nameLocation: 'middle', nameGap: 40 },
    series: visibleKeys.value.map((key, i) => ({
      name: key,
      type: 'line',
      smooth: false,
      symbol: 'none',
      lineStyle: { width: 2, color: COLORS[i % COLORS.length] },
      itemStyle: { color: COLORS[i % COLORS.length] },
      data: props.data.map((d) => (typeof d[key] === 'number' ? d[key] : null)),
      connectNulls: true,
    })),
  }
})
</script>

<template>
  <div class="bg-white dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-800 p-4">
    <div v-if="!data.length" class="text-gray-500 text-center py-10">No training history available for this run.</div>
    <div v-else-if="!visibleKeys.length" class="text-gray-500 text-center py-10">No numeric metrics found in history.</div>
    <ClientOnly v-else>
      <VChart :option="chartOption" :theme="isDark ? 'dark' : ''" autoresize style="height: 300px; width: 100%;" />
    </ClientOnly>
  </div>
</template>
