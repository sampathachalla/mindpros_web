import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Dev server only: when the sync tool republishes a scene, its manifest.json
// is the last file written. Tell the open preview so it reloads that scene's
// manifest and assets without a full page reload.
function cinematicRefresh() {
  return {
    name: 'mindpros-cinematic-refresh',
    apply: 'serve',
    configureServer(server) {
      const onChange = (file) => {
        const path = file.replaceAll('\\', '/')
        const match = path.match(/public\/cinematic\/(.+)\/manifest\.json$/)
        if (match) server.ws.send({ type: 'custom', event: 'cinematic:manifest', data: { publicDir: match[1] } })
      }
      server.watcher.on('add', onChange)
      server.watcher.on('change', onChange)
    },
  }
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss(), cinematicRefresh()],
  test: {
    include: ['src/**/*.test.{js,jsx}'],
  },
})
