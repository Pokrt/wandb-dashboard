/**
 * Global selection state — persists across navigation within the SPA session.
 */
export const useSelectionState = () =>
  useState<string[]>('selected_run_ids', () => [])
