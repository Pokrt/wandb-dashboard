<script setup lang="ts">
const colorMode = useColorMode()
const isDark = computed(() => colorMode.value === 'dark')
function toggle() {
  colorMode.preference = isDark.value ? 'light' : 'dark'
}
</script>

<template>
  <nav class="bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 px-6 py-3 flex items-center gap-4 transition-colors duration-200">
    <NuxtLink
      to="/"
      class="text-xl font-bold text-yellow-500 dark:text-yellow-400 hover:text-yellow-400 dark:hover:text-yellow-300 transition-colors tracking-tight"
    >
      W&amp;B Dashboard
    </NuxtLink>
    <span class="text-gray-400 dark:text-gray-600 text-sm hidden sm:inline">Training run explorer</span>

    <div class="ml-auto">
      <button
        @click="toggle"
        :title="isDark ? 'Switch to light mode' : 'Switch to dark mode'"
        class="flex items-center gap-1.5 text-xs px-2.5 py-1.5 rounded border transition-colors
               border-gray-300 dark:border-gray-700
               bg-gray-100 dark:bg-gray-800
               text-gray-600 dark:text-gray-400
               hover:bg-gray-200 dark:hover:bg-gray-700"
      >
        <!-- Sun icon (shown in dark mode to switch to light) -->
        <svg v-if="isDark" xmlns="http://www.w3.org/2000/svg" class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="5"/><path stroke-linecap="round" d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>
        </svg>
        <!-- Moon icon (shown in light mode to switch to dark) -->
        <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M21 12.79A9 9 0 1111.21 3a7 7 0 009.79 9.79z"/>
        </svg>
        {{ isDark ? 'Light' : 'Dark' }}
      </button>
    </div>
  </nav>
</template>
