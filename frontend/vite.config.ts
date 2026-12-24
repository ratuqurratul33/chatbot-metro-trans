import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      injectRegister: null,
      manifest: {
        id: '/',
        name: 'Tanya MJT · Metro Jabar Trans',
        short_name: 'Tanya MJT',
        description: 'Asisten rute, halte, tarif, dan pembayaran Metro Jabar Trans.',
        lang: 'id',
        start_url: '/',
        scope: '/',
        display: 'standalone',
        theme_color: '#eaf2ff',
        background_color: '#eaf2ff',
        icons: [
          { src: '/mjt-192.png', sizes: '192x192', type: 'image/png', purpose: 'any' },
          { src: '/mjt-512.png', sizes: '512x512', type: 'image/png', purpose: 'any maskable' },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{html,js,css,png}'],
        navigateFallbackDenylist: [/^\/api\//],
        runtimeCaching: [{
          urlPattern: ({ sameOrigin, url }) => sameOrigin && /^\/api\/(features|image|offline)$/.test(url.pathname),
          handler: 'NetworkFirst',
          options: { cacheName: 'mjt-passenger-data', cacheableResponse: { statuses: [200] } },
        }],
      },
    }),
  ],
  server: { proxy: { '/api': 'http://127.0.0.1:8501' } },
})
