import { defineConfig } from 'vite'

export default defineConfig({
  build: { target: ['es2018', 'chrome80'], cssTarget: 'chrome80' },
  server: { host: '127.0.0.1', proxy: { '/api': 'http://127.0.0.1:8765' } },
})
