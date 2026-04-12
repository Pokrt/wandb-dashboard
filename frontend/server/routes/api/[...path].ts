export default defineEventHandler(async (event) => {
  const path = event.path.replace(/^\/api/, '') || '/'
  // In Docker the backend service is always reachable at http://backend:8000.
  // Override API_BASE_URL for local dev (e.g. http://localhost:8000).
  const base = process.env.API_BASE_URL || 'http://backend:8000'
  return proxyRequest(event, base + path)
})
