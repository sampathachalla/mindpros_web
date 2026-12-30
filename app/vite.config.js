import { createReadStream } from 'node:fs'
import { stat } from 'node:fs/promises'
import { resolve, sep } from 'node:path'
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// The dev server lists the public files once, when it starts. Film pictures added later come
// straight from the disk, so new ones show without a restart.
const PICTURES = resolve(import.meta.dirname, 'public/cinematic')
const newPictures = {
  name: 'new-pictures',
  apply: 'serve',
  configureServer(server) {
    server.middlewares.use('/cinematic', async (req, res, next) => {
      let file
      try {
        file = resolve(PICTURES, `.${decodeURIComponent(req.url.split('?')[0])}`)
      } catch {
        return next()
      }
      if (req.method !== 'GET' || !file.startsWith(PICTURES + sep) || !/\.(webp|png|json)$/.test(file)) return next()
      const info = await stat(file).catch(() => null)
      if (!info?.isFile()) return next()
      const etag = `W/"${info.size}-${info.mtimeMs}"`
      res.setHeader('Cache-Control', 'no-cache')
      res.setHeader('ETag', etag)
      if (req.headers['if-none-match'] === etag) {
        res.statusCode = 304
        return res.end()
      }
      res.setHeader('Content-Type', { png: 'image/png', json: 'application/json' }[file.split('.').pop()] ?? 'image/webp')
      res.setHeader('Content-Length', info.size)
      createReadStream(file).on('error', () => res.destroy()).pipe(res)
    })
  },
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss(), newPictures],
  // Opening a picture counts as a change on Windows, and the dev server then reads its whole folder again:
  // thousands of film pictures arrive far too late. New pictures are served by newPictures above.
  server: { watch: { ignored: ['**/public/cinematic/**'] } },
})
