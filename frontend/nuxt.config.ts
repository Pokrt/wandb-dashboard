export default defineNuxtConfig({
  modules: ['@nuxtjs/tailwindcss', '@nuxtjs/color-mode'],

  colorMode: {
    classSuffix: '', // adds 'dark' class (Tailwind expects this, not 'dark-mode')
  },

  css: ['~/assets/css/main.css'],

  nitro: {},

  app: {
    head: {
      title: 'W&B Dashboard',
      meta: [{ name: 'viewport', content: 'width=device-width, initial-scale=1' }],
    },
  },

  compatibilityDate: '2024-11-01',
})
