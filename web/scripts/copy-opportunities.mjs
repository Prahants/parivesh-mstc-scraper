import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const src = path.resolve(__dirname, '..', '..', 'opportunities.json')
const dest = path.resolve(__dirname, '..', 'dist', 'opportunities.json')

if (!fs.existsSync(src)) {
  console.warn('copy-opportunities: missing', src)
  process.exit(0)
}
fs.mkdirSync(path.dirname(dest), { recursive: true })
fs.copyFileSync(src, dest)
