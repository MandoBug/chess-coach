import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// While I work on the page, it asks the API running on this computer.
const api = 'http://localhost:8000'

export default defineConfig({
  plugins: [react()],
  // Let the tests read the styles too. Without this they are empty.
  test: { css: true },
  server: {
    proxy: {
      '/bugs': api,
      '/puzzles': api,
      '/danger': api,
      '/games': api,
      '/insights': api,
      '/stats': api,
      '/look': api,
      '/health': api,
    },
  },
})
