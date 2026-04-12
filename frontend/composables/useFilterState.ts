/**
 * Global filter state — survives navigation within the same SPA session.
 * Nuxt's useState stores the ref in the Nuxt payload context so the same
 * reference is returned by every call to useFilterState() across components.
 */
export const useFilterState = () =>
  useState<Record<string, string>>('run_filters', () => ({
    gpu: '',
    status: '',
    date_from: '',
    date_to: '',
    command_contains: '',
  }))
