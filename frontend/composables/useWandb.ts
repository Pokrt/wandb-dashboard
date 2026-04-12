/**
 * Thin fetch wrappers — all calls go through Nuxt's Nitro proxy (/api → FastAPI).
 */

export const useWandb = () => {
  const fetchRuns = (filters: Record<string, string> = {}): Promise<any[]> => {
    const params = new URLSearchParams()
    Object.entries(filters).forEach(([k, v]) => {
      if (v) params.append(k, v)
    })
    const qs = params.toString()
    return $fetch<any[]>(`/api/runs${qs ? `?${qs}` : ''}`)
  }

  const fetchGpus = (): Promise<string[]> => $fetch<string[]>('/api/runs/gpus')

  const fetchRun = (runId: string): Promise<any> => $fetch<any>(`/api/runs/${runId}`)

  const fetchMetrics = (runId: string): Promise<any[]> =>
    $fetch<any[]>(`/api/runs/${runId}/metrics`)

  const fetchSystemMetrics = (runId: string): Promise<any[]> =>
    $fetch<any[]>(`/api/runs/${runId}/system`)

  return { fetchRuns, fetchGpus, fetchRun, fetchMetrics, fetchSystemMetrics }
}
