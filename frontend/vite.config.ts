import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Determine API URL for proxy
// In Docker, use backend service name; locally use localhost
function getApiUrl(): string {
  // Safely access process.env
  if (typeof process === 'undefined' || !process.env) {
    return 'http://backend:8000' // Default to Docker service name
  }

  // Check for explicit VITE_API_URL
  if (process.env.VITE_API_URL) {
    return process.env.VITE_API_URL
  }

  // Check if running in Docker
  if (process.env.DOCKER_ENV === 'true') {
    return 'http://backend:8000'
  }

  // Default to localhost for local development
  return 'http://localhost:8000'
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: true, // Listen on all addresses
    strictPort: true, // Exit if port is already in use
    hmr: {
      overlay: true, // Show errors in the browser overlay
    },
    proxy: {
      '/api': {
        target: getApiUrl(),
        changeOrigin: true,
        secure: false,
        rewrite: (path) => path.replace(/^\/api/, '/api'),
      },
    },
  },
  preview: {
    port: 3000,
    host: true,
    strictPort: true,
  },
})
