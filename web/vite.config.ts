import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// While I work on the page, it asks the API running on this computer.
const api = 'http://localhost:8000'

export default defineConfig({
  plugins: [react()],
  server: { proxy: { '/bugs': api, '/insights': api, '/stats': api, '/health': api } },
})
