import { defineConfig, type ViteDevServer } from 'vite'
import react from '@vitejs/plugin-react'
import fs from 'node:fs'
import path from 'node:path'
import type { IncomingMessage, ServerResponse } from 'node:http'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const opportunitiesPath = path.resolve(__dirname, '..', 'opportunities.json')

/** Serve and copy repo-root opportunities.json so the app can fetch it at runtime. */
function opportunitiesJsonPlugin() {
  return {
    name: 'opportunities-json',
    configureServer(server: ViteDevServer) {
      server.middlewares.use(
        (req: IncomingMessage, res: ServerResponse, next: () => void) => {
          const url = req.url?.split('?')[0]
          if (url !== '/opportunities.json') {
            next()
            return
          }
          try {
            const body = fs.readFileSync(opportunitiesPath)
            res.setHeader('Content-Type', 'application/json; charset=utf-8')
            res.end(body)
          } catch {
            res.statusCode = 404
            res.end('[]')
          }
        },
      )
    },
  }
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), opportunitiesJsonPlugin()],
})
