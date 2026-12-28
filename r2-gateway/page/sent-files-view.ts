/**
 * The list of files sent, with what each one is.
 *
 * The model guesses what a file is. The person is asked about it only if the model was unsure, or thinks that the file
 * is not what it was sent as.
 */

import type { Label, Upload } from '../src/schemas'
import { byId, make } from './elements'
import { drawLabelForm } from './label-form'
import { KIND_NAMES } from './names'
import { findPlace, findRequest, redraw, sentFiles, uploadsBeingCorrected, uploadsBeingIdentified } from './state'

/** Draws the list, with the files that have a question for the person first. */
export function drawSentFiles(): void {
  const list = byId('sent-files')

  // Drawing the list again would lose what the person is choosing in it.
  const isPersonAnswering = list.contains(document.activeElement) && document.activeElement?.closest('form')
  if (isPersonAnswering) return

  const files = sentFiles()
  const questions = files.filter(needsPerson)
  const others = files.filter((upload) => !needsPerson(upload))
  list.replaceChildren(...[...questions, ...others].map(drawSentFile))

  const toCheck = questions.length ? `, ${questions.length} to check` : ''
  byId('sent-count').textContent = files.length ? `${files.length} sent and waiting for Claude${toCheck}` : ''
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
  const fileName = make('span', { className: 'file-name', textContent: upload.file_name })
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
