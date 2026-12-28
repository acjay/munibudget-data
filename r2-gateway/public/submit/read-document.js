/**
 * Reads the first pages of a file, for the model that guesses what it is.
 *
 * A PDF file gives the text of its first pages, or pictures of them if they are scans. The model costs less to ask
 * about text. Other files give only their name.
 */

/** @typedef {import('../../src/schemas').Excerpt} Excerpt */
/** @typedef {import('pdfjs-dist').PDFDocumentProxy} PdfDocument */
/** @typedef {import('pdfjs-dist').PDFPageProxy} PdfPage */

const VENDOR = new URL('vendor/', import.meta.url).href

/** The cover, certification and first sheets say what a document is. */
const TEXT_PAGES = 4
const MAX_TEXT_LENGTH = 6000

/** With less text than this, the pages are taken to be scans. */
const MIN_TEXT_LENGTH = 300
const PICTURE_PAGES = 2

/** The model scales larger pictures down to about this many pixels. */
const PICTURE_PIXELS = 1_000_000
const PICTURE_QUALITY = 0.8

/** @type {Promise<typeof import('pdfjs-dist')> | undefined} */
let pdfjs

/** Loads pdf.js when it is first needed. It is not in git: see scripts/copy-pdfjs.mjs. */
function loadPdfjs() {
  pdfjs ??= import(`${VENDOR}pdf.min.mjs`).then((library) => {
    library.GlobalWorkerOptions.workerSrc = `${VENDOR}pdf.worker.min.mjs`
    return library
  })
  return pdfjs
}

/**
 * Gives what the model needs to see of a file. A PDF file that cannot be read gives only its name.
 *
 * @param {File} file
 * @returns {Promise<Excerpt>}
 */
export async function readExcerpt(file) {
  const excerpt = { file_name: file.name.slice(0, 300), text: '', images: /** @type {string[]} */ ([]) }
  if (!/\.pdf$/i.test(file.name) && file.type !== 'application/pdf') return excerpt

  try {
    const { getDocument } = await loadPdfjs()
    const loading = getDocument({
      data: await file.arrayBuffer(),
      wasmUrl: `${VENDOR}wasm/`,
      standardFontDataUrl: `${VENDOR}standard_fonts/`,

      // The page's security policy allows no fonts, so letters are drawn as shapes.
      disableFontFace: true,
    })
    try {
      const pdf = await loading.promise
      excerpt.text = await readText(pdf)
      if (excerpt.text.length < MIN_TEXT_LENGTH) excerpt.images = await drawPages(pdf)
    } finally {
      await loading.destroy()
    }
  } catch (error) {
    console.error(error)
  }

  return excerpt
}

/** @param {PdfDocument} pdf */
async function readText(pdf) {
  const texts = []
  for (let number = 1; number <= Math.min(TEXT_PAGES, pdf.numPages); number += 1) {
    const { items } = await (await pdf.getPage(number)).getTextContent()
    texts.push(items.map((item) => ('str' in item ? item.str : '')).join(' '))
  }

  return texts
    .join('\n')
    .replace(/[^\S\n]+/g, ' ')
    .trim()
    .slice(0, MAX_TEXT_LENGTH)
}

/** @param {PdfDocument} pdf */
async function drawPages(pdf) {
  const pictures = []
  for (let number = 1; number <= Math.min(PICTURE_PAGES, pdf.numPages); number += 1) {
    pictures.push(await drawPage(await pdf.getPage(number)))
  }

  return pictures
}

/** @param {PdfPage} page */
async function drawPage(page) {
  const { width, height } = page.getViewport({ scale: 1 })
  const viewport = page.getViewport({ scale: Math.sqrt(PICTURE_PIXELS / (width * height)) })
  const canvas = document.createElement('canvas')
  canvas.width = Math.floor(viewport.width)
  canvas.height = Math.floor(viewport.height)
  await page.render({ canvas, viewport }).promise
  return canvas.toDataURL('image/jpeg', PICTURE_QUALITY)
}
