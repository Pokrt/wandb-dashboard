<script setup lang="ts">
type SortKey = 'display_name' | 'state' | 'gpu' | 'created_at' | 'duration_secs'

const sortKey = ref<SortKey>('created_at')
const sortDir = ref<'asc' | 'desc'>('desc')

const props = defineProps<{ runs: any[]; loading: boolean }>()

const emit = defineEmits<{
  (e: 'selectionChange', ids: string[]): void
}>()

// Persist selection so navigating back to the list restores ticks
const selectionState = useSelectionState()
const selected = ref<Set<string>>(new Set(selectionState.value))

// Push changes into global state + notify parent
function _commit() {
  const ids = [...selected.value]
  selectionState.value = ids
  emit('selectionChange', ids)
}

// Keep selection in sync if runs list changes (filtered out runs get deselected)
watch(() => props.runs, (newRuns) => {
  const validIds = new Set(newRuns.map((r: any) => r.id))
  const pruned = new Set([...selected.value].filter((id) => validIds.has(id)))
  if (pruned.size !== selected.value.size) {
    selected.value = pruned
    _commit()
  }
})

function toggleRun(id: string) {
  if (selected.value.has(id)) {
    selected.value.delete(id)
  } else {
    selected.value.add(id)
  }
  selected.value = new Set(selected.value) // trigger reactivity
  _commit()
}

const allChecked = computed(
  () => sorted.value.length > 0 && sorted.value.every((r: any) => selected.value.has(r.id)),
)
const someChecked = computed(
  () => sorted.value.some((r: any) => selected.value.has(r.id)) && !allChecked.value,
)

function toggleAll() {
  if (allChecked.value) {
    sorted.value.forEach((r: any) => selected.value.delete(r.id))
  } else {
    sorted.value.forEach((r: any) => selected.value.add(r.id))
  }
  selected.value = new Set(selected.value)
  _commit()
}

function toggleSort(key: SortKey) {
  if (sortKey.value === key) {
    sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortKey.value = key
    sortDir.value = 'desc'
  }
}

const sorted = computed(() =>
  [...props.runs].sort((a, b) => {
    const av = a[sortKey.value] ?? ''
    const bv = b[sortKey.value] ?? ''
    const cmp = av < bv ? -1 : av > bv ? 1 : 0
    return sortDir.value === 'asc' ? cmp : -cmp
  })
)

function formatDuration(secs: number | null) {
  if (!secs) return '—'
  const h = Math.floor(secs / 3600)
  const m = Math.floor((secs % 3600) / 60)
  const s = Math.floor(secs % 60)
  if (h > 0) return `${h}h ${m}m`
  if (m > 0) return `${m}m ${s}s`
  return `${s}s`
}

function statusCls(state: string) {
  return (
    {
      finished: 'bg-green-900/60 text-green-300 border-green-800',
      running: 'bg-blue-900/60 text-blue-300 border-blue-800',
      failed: 'bg-red-900/60 text-red-300 border-red-800',
      crashed: 'bg-orange-900/60 text-orange-300 border-orange-800',
    }[state] ?? 'bg-gray-800 text-gray-400 border-gray-700'
  )
}

function sortIcon(key: SortKey) {
  if (sortKey.value !== key) return ''
  return sortDir.value === 'asc' ? ' ↑' : ' ↓'
}

// Config keys commonly used as hyperparams — shown inline in the table
const HYPER_KEYS = new Set([
  'window_size', 'sliding_window', 'lr', 'learning_rate',
  'batch_size', 'epochs', 'model', 'model_name', 'seq_len',
])
</script>

<template>
  <div class="overflow-x-auto rounded-lg border border-gray-200 dark:border-gray-800">
    <table class="w-full text-sm">
      <thead class="bg-gray-50 dark:bg-gray-900 text-gray-500 dark:text-gray-400 text-xs uppercase tracking-wide">
        <tr>
          <!-- Select-all checkbox -->
          <th class="px-3 py-3 w-8">
            <input
              type="checkbox"
              :checked="allChecked"
              :indeterminate="someChecked"
              @change="toggleAll"
              class="accent-yellow-400 w-4 h-4 cursor-pointer"
            />
          </th>
          <th
            class="px-4 py-3 text-left cursor-pointer hover:text-gray-800 dark:hover:text-gray-200 select-none"
            @click="toggleSort('display_name')"
          >
            Run{{ sortIcon('display_name') }}
          </th>
          <th
            class="px-4 py-3 text-left cursor-pointer hover:text-gray-800 dark:hover:text-gray-200 select-none"
            @click="toggleSort('state')"
          >
            Status{{ sortIcon('state') }}
          </th>
          <th
            class="px-4 py-3 text-left cursor-pointer hover:text-gray-800 dark:hover:text-gray-200 select-none"
            @click="toggleSort('gpu')"
          >
            GPU{{ sortIcon('gpu') }}
          </th>
          <th class="px-4 py-3 text-left">Hyperparams</th>
          <th class="px-4 py-3 text-left">Command</th>
          <th
            class="px-4 py-3 text-right cursor-pointer hover:text-gray-800 dark:hover:text-gray-200 select-none"
            @click="toggleSort('duration_secs')"
          >
            Duration{{ sortIcon('duration_secs') }}
          </th>
          <th
            class="px-4 py-3 text-right cursor-pointer hover:text-gray-800 dark:hover:text-gray-200 select-none"
            @click="toggleSort('created_at')"
          >
            Created{{ sortIcon('created_at') }}
          </th>
        </tr>
      </thead>

      <tbody class="divide-y divide-gray-100 dark:divide-gray-800">
        <tr v-if="loading">
          <td colspan="8" class="px-4 py-12 text-center text-gray-500">Loading runs…</td>
        </tr>
        <tr v-else-if="!sorted.length">
          <td colspan="8" class="px-4 py-12 text-center text-gray-500">No runs match your filters.</td>
        </tr>

        <tr
          v-for="run in sorted"
          :key="run.id"
          :class="['transition-colors', selected.has(run.id) ? 'bg-yellow-50 dark:bg-yellow-950/20' : 'hover:bg-gray-50 dark:hover:bg-gray-900/50']"
        >
          <!-- Checkbox -->
          <td class="px-3 py-3">
            <input
              type="checkbox"
              :checked="selected.has(run.id)"
              @change="toggleRun(run.id)"
              class="accent-yellow-400 w-4 h-4 cursor-pointer"
            />
          </td>

          <!-- Name -->
          <td class="px-4 py-3">
            <NuxtLink
              :to="`/runs/${run.id}`"
              class="text-yellow-400 hover:text-yellow-300 font-medium transition-colors"
            >
              {{ run.display_name || run.name }}
            </NuxtLink>
            <div class="text-xs text-gray-400 dark:text-gray-600 mt-0.5 font-mono">{{ run.id }}</div>
          </td>

          <!-- Status -->
          <td class="px-4 py-3">
            <span :class="['border text-xs font-medium px-2 py-0.5 rounded', statusCls(run.state)]">
              {{ run.state }}
            </span>
          </td>

          <!-- GPU -->
          <td class="px-4 py-3 text-gray-700 dark:text-gray-300 whitespace-nowrap">{{ run.gpu || '—' }}</td>

          <!-- Key hyperparams from config -->
          <td class="px-4 py-3">
            <div class="flex flex-wrap gap-1">
              <template v-for="(val, key) in run.config" :key="key">
                <span
                  v-if="HYPER_KEYS.has(String(key).toLowerCase())"
                  class="bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 text-xs px-1.5 py-0.5 rounded border border-gray-300 dark:border-gray-700"
                >
                  {{ key }}={{ val }}
                </span>
              </template>
            </div>
          </td>

          <!-- Command (truncated) -->
          <td
            class="px-4 py-3 text-gray-500 dark:text-gray-400 text-xs font-mono max-w-xs truncate"
            :title="run.command"
          >
            {{ run.command || '—' }}
          </td>

          <!-- Duration -->
          <td class="px-4 py-3 text-right text-gray-700 dark:text-gray-300 whitespace-nowrap">
            {{ formatDuration(run.duration_secs) }}
          </td>

          <!-- Created at -->
          <td class="px-4 py-3 text-right text-gray-500 dark:text-gray-400 whitespace-nowrap">
            {{ run.created_at ? new Date(run.created_at).toLocaleDateString() : '—' }}
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
