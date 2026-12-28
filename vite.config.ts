import { defineConfig } from 'vite'
export default defineConfig({
  base: '/sakura-bay-residence/',
  build: { target: 'es2020', chunkSizeWarningLimit: 850 }
})
