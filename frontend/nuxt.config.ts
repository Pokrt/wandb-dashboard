// API_BASE_URL can be overridden via environment variable (used in Docker)
const apiBaseUrl = process.env.API_BASE_URL || 'http://localhost:8000'

export default defineNuxtConfig({
  modules: ['@nuxtjs/tailwindcss', '@nuxtjs/color-mode'],

  colorMode: {
    classSuffix: '', // adds 'dark' class (Tailwind expects this, not 'dark-mode')
  },

  css: ['~/assets/css/main.css'],

  nitro: {
    routeRules: {
      // Proxy /api/* → FastAPI backend (strips the /api prefix)
      '/api/**': { proxy: `${apiBaseUrl}/**` },
    },
  },

  app: {
    head: {
      title: 'W&B Dashboard',
      meta: [{ name: 'viewport', content: 'width=device-width, initial-scale=1' }],
    },
  },

  compatibilityDate: '2024-11-01',
})
