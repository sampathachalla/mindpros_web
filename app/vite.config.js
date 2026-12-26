import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Opening a picture counts as a change on Windows, and the dev server then reads its whole folder again:
  // thousands of film pictures arrive far too late. After adding pictures, restart `npm run dev`.
  server: { watch: { ignored: ['**/public/cinematic/**'] } },
})
