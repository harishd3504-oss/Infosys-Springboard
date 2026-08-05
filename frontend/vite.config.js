import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/auth': 'http://localhost:8000',
      '/dashboard': 'http://localhost:8000',
      '/assessment': 'http://localhost:8000',
      '/learning-path': 'http://localhost:8000',
      '/lessons': 'http://localhost:8000',
      '/quiz': 'http://localhost:8000',
      '/voice': 'http://localhost:8000',
      '/progress': 'http://localhost:8000',
      '/recommendations': 'http://localhost:8000',
      '/tutor': 'http://localhost:8000',
      '/admin': 'http://localhost:8000',
    }
  }
})
