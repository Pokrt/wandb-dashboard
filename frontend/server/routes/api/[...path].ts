export default defineEventHandler(async (event) => {
  const path = event.path.replace(/^\/api/, '') || '/'
  const base = process.env.API_BASE_URL || 'http://localhost:8000'
  return proxyRequest(event, base + path)
})
