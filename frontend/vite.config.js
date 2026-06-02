import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// El front llama a /api/* y Vite lo redirige al backend FastAPI en :8000
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
