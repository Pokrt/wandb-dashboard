<script setup lang="ts">
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent])

const COLORS = ['#facc15', '#60a5fa', '#34d399', '#f87171']

const props = defineProps<{ data: Record<string, any>[] }>()

const colorMode = useColorMode()
const isDark = computed(() => colorMode.value === 'dark')

const gpuKeys = computed(() => {
  if (!props.data.length) return []
  return Object.keys(props.data[0]).filter((k) => /^system\/gpu\.\d+\.gpu$/.test(k))
})

const chartOption = computed(() => {
  const labels = props.data.map((d) => {
    if (d._runtime != null) {
      const mins = Math.round((d._runtime as number) / 60)
      return `${mins}m`
    }
    return ''
  })
  return {
    backgroundColor: 'transparent',
    animation: false,
    tooltip: { trigger: 'axis' },
    legend: {
      data: gpuKeys.value.map((k, i) => `GPU ${k.match(/gpu\.(\d+)/)?.[1] ?? i} util %`),
      bottom: 0,
    },
    grid: { left: 10, right: 20, top: 10, bottom: 60, containLabel: true },
    xAxis: {
      type: 'category',
      data: labels,
      boundaryGap: false,
      name: 'Time',
      nameLocation: 'middle',
      nameGap: 30,
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: { formatter: '{value}%' },
      name: 'Utilisation %',
      nameLocation: 'middle',
      nameGap: 40,
    },
    series: gpuKeys.value.map((key, i) => {
      const gpuIndex = key.match(/gpu\.(\d+)/)?.[1] ?? i
      return {
        name: `GPU ${gpuIndex} util %`,
        type: 'line',
        smooth: false,
        symbol: 'none',
        lineStyle: { width: 2, color: COLORS[i % COLORS.length] },
        itemStyle: { color: COLORS[i % COLORS.length] },
        data: props.data.map((d) => (typeof d[key] === 'number' ? d[key] : null)),
        connectNulls: true,
      }
    }),
  }
})
</script>

<template>
  <div class="bg-white dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-800 p-4">
    <div v-if="!data.length" class="text-gray-500 text-center py-10">No system metrics available for this run.</div>
    <div v-else-if="!gpuKeys.length" class="text-gray-500 text-center py-10">
      No GPU utilisation data found. W&B logs this under
      <code class="text-xs bg-gray-100 dark:bg-gray-800 px-1 rounded">system/gpu.N.gpu</code> keys.
    </div>
    <ClientOnly v-else>
      <VChart :option="chartOption" :theme="isDark ? 'dark' : ''" autoresize style="height: 300px; width: 100%;" />
    </ClientOnly>
  </div>
</template>
