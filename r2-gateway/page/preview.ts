/**
 * The preview: a file that was sent, over the rest of the page, with the form that says what it is beside it.
 *
 * It opens from the list of files sent. After an answer it goes on to the next file that has a question, and closes
 * when there is none. A file can be answered as soon as it has been looked at itself, even while others are still being
 * sent or looked at: unlike in the list, nothing here moves under the person's pointer.
 */

import type { Upload } from '../src/schemas'
import { fileAddress } from './api'
import { byId, make } from './elements'
import { drawLabelForm } from './label-form'
import { isDoubtful, listQuestions, needsPerson } from './questions'
import { sentFiles, uploadsBeingIdentified } from './state'

/** Asks the browser's PDF viewer to fit the page's width, and to leave out its column of small pages. */
const VIEWER_OPTIONS = '#navpanes=0&view=FitH'

/** The file on show, by upload ID. */
let shownId: string | null = null

/** What the file and the panel on show were drawn from, so that what is typed stays while nothing changes. */
let drawnFrom = ''

/** The upload whose file is in the dialog, which can be the one before `shownId` until it is drawn. */
let fileOnShow: string | null = null

function previewDialog(): HTMLDialogElement {
  return byId('preview') as HTMLDialogElement
}

/** Sets up the dialog. Call it once. */
export function preparePreview(): void {
  const dialog = previewDialog()
  dialog.addEventListener('close', () => {
    shownId = null
    drawnFrom = ''
    dialog.replaceChildren()
  })

  // The dialog has no padding, so a click on the dialog itself is one on the page behind it.
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) dialog.close()
  })
}

export function openPreview(upload: Upload): void {
  shownId = upload.id
  drawPreview()

  const dialog = previewDialog()
  if (!dialog.open) dialog.showModal()
  dialog.querySelector<HTMLElement>('form .primary')?.focus()
}

/** Draws the preview again, if it is open. */
export function drawPreview(): void {
  if (!shownId) return

  const dialog = previewDialog()
  const upload = sentFiles().find((candidate) => candidate.id === shownId)
  if (!upload) {
    // Claude has dealt with the file in the meantime.
    dialog.close()

    return
  }

  const source = JSON.stringify(upload)
  if (source !== drawnFrom) {
    drawnFrom = source

    // Putting the same file in again would load it again, and lose the page that the person has scrolled to.
    const panel = dialog.querySelector('.panel')
    if (panel && fileOnShow === upload.id) panel.replaceWith(drawPanel(upload))
    else dialog.replaceChildren(drawPanel(upload), drawFile(upload))
    fileOnShow = upload.id
  }

  const isWaiting = uploadsBeingIdentified.has(upload.id)
  for (const control of dialog.querySelectorAll<HTMLButtonElement>('form :is(button, input, select)')) {
    control.disabled = isWaiting
  }

  const count = listQuestions().length
  dialog.querySelector('.count')!.textContent = isWaiting
    ? 'This file is still being looked at. You can answer in a moment.'
    : `${count} to check`
}

function drawPanel(upload: Upload): HTMLElement {
  const problem = make('p', { className: 'problem', role: 'alert' })
  const form = drawLabelForm(upload, isDoubtful(upload), (isSaved) => {
    // The person may have moved on by themselves while the answer was being stored.
    if (shownId !== upload.id) return

    if (isSaved) showNextQuestion(upload)
    else problem.textContent = byId('message').textContent
  })

  // Moving on without an answer is only of use among files that have a question.
  const skip = make('button', { type: 'button', textContent: 'Next file' })
  skip.addEventListener('click', () => showNextQuestion(upload))
  const close = make('button', { type: 'button', textContent: 'Close' })
  close.addEventListener('click', () => previewDialog().close())

  return make('div', { className: 'panel' }, [
    make('p', { className: 'count', role: 'status' }),
    make('h2', { textContent: upload.file_name }),
    form,
    problem,
    make('div', { className: 'actions' }, needsPerson(upload) ? [skip, close] : [close]),
    make('a', { href: fileAddress(upload.key), target: '_blank', rel: 'noopener', textContent: 'Open in a new tab' }),
  ])
}

/** The file itself, or a link to download it if the browser cannot show it. */
function drawFile(upload: Upload): HTMLElement {
  const address = fileAddress(upload.key)
  if (/\.pdf$/i.test(upload.key)) {
    return make('iframe', { src: address + VIEWER_OPTIONS, title: upload.file_name })
  }

  return make('div', { className: 'no-preview' }, [
    make('p', { textContent: 'This kind of file cannot be shown here.' }),
    make('a', { className: 'button', href: address, textContent: 'Download it' }),
  ])
}

/** Shows the next file with a question after this one, starting again from the top, or closes if there is no other. */
function showNextQuestion(upload: Upload): void {
  const files = sentFiles()
  const position = files.findIndex((candidate) => candidate.id === upload.id)
  const next = [...files.slice(position + 1), ...files.slice(0, Math.max(position, 0))].find(needsPerson)
  if (next) openPreview(next)
  else previewDialog().close()
}
