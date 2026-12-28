/**
 * Copies the parts of pdf.js that the file submission page uses from node_modules to public/submit/vendor/, which is
 * not in git. Wrangler runs this before it serves or deploys the Worker ("build" in wrangler.jsonc).
 */

import { cp, mkdir, rm } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

const source = fileURLToPath(new URL('../node_modules/pdfjs-dist/', import.meta.url))
const target = fileURLToPath(new URL('../public/submit/vendor/', import.meta.url))

await rm(target, { recursive: true, force: true })
await mkdir(target, { recursive: true })

// The legacy build also runs in browsers that are a few years old. wasm/ decodes the images of scanned pages, and
// standard_fonts/ draws text whose font is not in the file. QuickJS, which would run scripts in PDF files, is left out.
await cp(`${source}legacy/build/pdf.min.mjs`, `${target}pdf.min.mjs`)
await cp(`${source}legacy/build/pdf.worker.min.mjs`, `${target}pdf.worker.min.mjs`)
await cp(`${source}wasm`, `${target}wasm`, { recursive: true, filter: (path) => !path.includes('quickjs') })
await cp(`${source}standard_fonts`, `${target}standard_fonts`, { recursive: true })
