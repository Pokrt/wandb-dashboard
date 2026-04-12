/**
 * Simple dark/light mode toggle.
 * Stores preference in localStorage and applies/removes the `dark` class on <html>.
 */
export const useColorMode = () => {
  const isDark = useState<boolean>('color_mode_dark', () => true)

  function apply(dark: boolean) {
    if (import.meta.client) {
      document.documentElement.classList.toggle('dark', dark)
      localStorage.setItem('color_mode', dark ? 'dark' : 'light')
    }
  }

  function toggle() {
    isDark.value = !isDark.value
    apply(isDark.value)
  }

  function init() {
    if (!import.meta.client) return
    const stored = localStorage.getItem('color_mode')
    const prefersDark = stored
      ? stored === 'dark'
      : window.matchMedia('(prefers-color-scheme: dark)').matches
    isDark.value = prefersDark
    apply(prefersDark)
  }

  return { isDark, toggle, init }
}
