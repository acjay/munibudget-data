/**
 * The list of files sent, with what each one is.
 *
 * The model guesses what a file is. The person is asked about it only if the model was unsure, or thinks that the file
 * is not what it was sent as.
 *
 * The list must not move under the person's pointer. Nothing in it can be answered while files are still being sent or
 * looked at, and a file that was asked about keeps its place after the answer.
 */

import type { Label, Upload } from '../src/schemas'
import { fileAddress } from './api'
import { byId, make } from './elements'
import { drawLabelForm } from './label-form'
import { KIND_NAMES } from './names'
import {
  findPlace,
  findRequest,
  isUnsettled,
  redraw,
  sentFiles,
  uploadsBeingCorrected,
  uploadsBeingIdentified,
} from './state'

/** A file's row, and what it was drawn from. */
type Row = { source: string; element: HTMLElement }

/** The rows on screen, by upload ID. A row is kept while nothing about its file changes, with what is typed in it. */
let rows = new Map<string, Row>()

/** The files that the person has been asked about since files were last sent, by upload ID. They are listed first. */
const askedUploads = new Set<string>()

/** Draws the list, with the files that have a question for the person first. */
export function drawSentFiles(): void {
  const list = byId('sent-files')
  const isWaiting = isUnsettled()

  // Drawing the list again would take the focus from the field that the person is in.
  const isPersonAnswering = list.contains(document.activeElement) && document.activeElement?.closest('form')
  if (isPersonAnswering && !isWaiting) return

  const files = sentFiles()
  const questions = files.filter(needsPerson)
  if (isWaiting) askedUploads.clear()
  for (const { id } of questions) if (!uploadsBeingCorrected.has(id)) askedUploads.add(id)

  const asked = files.filter(({ id }) => askedUploads.has(id))
  const others = files.filter(({ id }) => !askedUploads.has(id))
  showRows(list, [...asked, ...others])
  for (const control of list.querySelectorAll<HTMLButtonElement>('button, input, select')) control.disabled = isWaiting

  byId('sent-count').textContent = files.length ? describeCount(files.length, questions.length, isWaiting) : ''
}

/** Puts the files' rows in the list, and leaves it alone if they are all there already. */
function showRows(list: HTMLElement, files: Upload[]): void {
  rows = new Map(files.map((upload) => [upload.id, rowOf(upload)]))
  const elements = [...rows.values()].map((row) => row.element)
  const isSame =
    elements.length === list.children.length && elements.every((row, index) => row === list.children[index])
  if (!isSame) list.replaceChildren(...elements)
}

/** A file's row: the one on screen, unless something that it shows has changed. */
function rowOf(upload: Upload): Row {
  const source = JSON.stringify([
    upload,
    uploadsBeingIdentified.has(upload.id),
    uploadsBeingCorrected.has(upload.id),

    // The names of places and requests can load after the files, and requests can leave the list.
    findPlace((place) => place.code === upload.label?.town_code)?.name,
    findRequest(upload.request_id),
    findRequest(upload.answers),
  ])
  const row = rows.get(upload.id)

  return row?.source === source ? row : { source, element: drawSentFile(upload) }
}

function describeCount(fileCount: number, questionCount: number, isWaiting: boolean): string {
  const sent = `${fileCount} sent and waiting for Claude`
  if (!isWaiting) return questionCount ? `${sent}, ${questionCount} to check` : sent

  const toCheck = questionCount ? `, ${questionCount} to check so far` : ''
  return `${sent}${toCheck}. You can answer once every file has been looked at.`
}

/** Whether only a person can say what a file is. */
function needsPerson(upload: Upload): boolean {
  if (uploadsBeingIdentified.has(upload.id)) return false

  if (uploadsBeingCorrected.has(upload.id) || isDoubtful(upload)) return true

  return !upload.request_id && !upload.label?.is_sure
}

/** Whether the model is sure that a file is not what it was sent as. */
function isDoubtful({ request_id, label, is_as_requested }: Upload): boolean {
  return Boolean(request_id && label?.source === 'model' && label.is_sure && !is_as_requested)
}

function drawSentFile(upload: Upload): HTMLElement {
  const fileName = make('a', {
    className: 'file-name',
    href: fileAddress(upload.key),
    target: '_blank',
    rel: 'noopener',
    title: 'Look at the file',
    textContent: upload.file_name,
  })
  if (uploadsBeingIdentified.has(upload.id)) {
    return make('li', {}, [fileName, make('span', { textContent: 'Looking at it…' })])
  }

  if (needsPerson(upload)) {
    return make('li', { className: 'question' }, [fileName, drawLabelForm(upload, isDoubtful(upload))])
  }

  const change = make('button', { type: 'button', textContent: 'Change' })
  change.addEventListener('click', () => {
    uploadsBeingCorrected.add(upload.id)
    redraw()
  })

  return make('li', {}, [fileName, make('span', { textContent: describeSentFile(upload) }), change])
}

function describeSentFile(upload: Upload): string {
  const request = findRequest(upload.answers)
  if (request) return `${request.town}, ${request.document}: on the list ✓`

  if (!upload.label) return 'Sent'

  return `${describeLabel(upload.label)}: not on the list, kept as an extra`
}

/** What a label says, without the parts that are not known, e.g. "Metuchen, 2025 audit". */
function describeLabel({ town_code, year, kind }: Label): string {
  const place = findPlace((candidate) => candidate.code === town_code)
  const document = year ? `${year} ${KIND_NAMES[kind]}` : KIND_NAMES[kind]

  return place ? `${place.name}, ${document}` : document
}
