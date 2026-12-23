import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  optimizeDeps: {
    exclude: ['maplibre-gl'],
  },
  server: {
    proxy: {
      '/trips': 'http://127.0.0.1:8000',
      '/places': 'http://127.0.0.1:8000',
      '/food': 'http://127.0.0.1:8000',
    },
  },
})