/**
 * Sending things to the Worker: files, what a person says that a file is, and reports that a file is missing.
 *
 * Each function shows its own result or failure as the page's message, so none of them throws an error.
 */

import type { ShownRequest, Upload } from '../src/schemas'
import { identifyUpload, type PersonLabel, storeFile, storeLabel, storeMissingReport } from './api'
import { describeError, showMessage } from './elements'
import { readExcerpt } from './read-document'
import {
  findRequest,
  refresh,
  showNext,
  shownRequest,
  showSignInIfRefused,
  uploadsBeingCorrected,
  uploadsBeingIdentified,
  whileUnsettled,
} from './state'

/** Cloudflare refuses larger requests. */
const MAX_FILE_BYTES = 100_000_000

/** The Worker refuses longer notes. */
const MAX_NOTE_LENGTH = 300

/** After this long, the person is asked instead of the model, because the questions about other files are waiting too. */
const MAX_IDENTIFYING_MS = 60_000

/** How many files are on their way. */
let sendingCount = 0

/** The end of the line of files to identify. They take turns, so that sending does not wait for them. */
let lastIdentification: Promise<void> = Promise.resolve()

export function isSending(): boolean {
  return sendingCount > 0
}

/**
 * Sends files one after another, for a request, or for none in particular if that is null.
 *
 * Moves on to the next request only if the files were for the one that is still on screen, and all of them arrived.
 */
export async function sendFiles(files: File[], request: ShownRequest | null): Promise<void> {
  await whileUnsettled(() => sendEach(files, request))
}

async function sendEach(files: File[], request: ShownRequest | null): Promise<void> {
  const shownRequestId = shownRequest()?.id
  const sentNames: string[] = []
  const failures: string[] = []

  for (const file of files) {
    showMessage(`Sending ${file.name}…`)
    sendingCount += 1
    try {
      await sendFile(file, request?.id, shownRequestId)
      sentNames.push(file.name)
    } catch (error) {
      failures.push(`${file.name} was not sent: ${describeError(error)}.`)
    } finally {
      sendingCount -= 1
    }
  }

  await finishSending(request, sentNames.length > 0 && failures.length === 0)

  const target = request ? ` for ${request.town}, ${request.document}` : ''
  const received = sentNames.length ? [`Received ${sentNames.join(', ')}${target}.`] : []
  showMessage([...received, ...failures].join(' '), failures.length > 0)
}

/** Stores one file, and puts it in line to be identified. Throws an error if it could not be stored. */
async function sendFile(file: File, requestId?: string, shownRequestId?: string): Promise<void> {
  if (file.size > MAX_FILE_BYTES) throw new Error('it is over 100 MB, so attach it to the Claude session instead')

  const sha256 = await hashFile(file)
  const uploadId = await showSignInIfRefused(storeFile({ file, sha256, requestId, shownRequestId }))
  identifyLater(uploadId, file)
}

/** The SHA-256 of a file, in hexadecimal. The Worker compares it with what arrives. */
async function hashFile(file: File): Promise<string> {
  const hash = await crypto.subtle.digest('SHA-256', await file.arrayBuffer())

  return Array.from(new Uint8Array(hash), (byte) => byte.toString(16).padStart(2, '0')).join('')
}

/** Reads the new state, and shows the next request if this one is done and still on screen. */
async function finishSending(request: ShownRequest | null, isDone: boolean): Promise<void> {
  const wasShown = request !== null && shownRequest()?.id === request.id

  // What was sent is already stored, so a failure here only leaves the lists out of date.
  await refresh().catch(console.error)

  // A request that Claude has dealt with in the meantime is no longer on the list.
  const current = request && findRequest(request.id)
  if (wasShown && isDone && current) showNext(current)
}

/** Has the model guess what a stored file is, after the files before it. If it cannot, the page asks the person. */
function identifyLater(uploadId: string, file: File): void {
  uploadsBeingIdentified.add(uploadId)
  const previous = lastIdentification
  lastIdentification = whileUnsettled(async () => {
    await previous
    try {
      await Promise.race([identify(uploadId, file), failAfter(MAX_IDENTIFYING_MS)])
    } catch (error) {
      console.error(error)
    } finally {
      uploadsBeingIdentified.delete(uploadId)
    }

    // The guess is already stored, so a failure here only leaves the lists out of date.
    await refresh().catch(console.error)
  })
}

async function identify(uploadId: string, file: File): Promise<void> {
  await showSignInIfRefused(identifyUpload(uploadId, await readExcerpt(file)))
}

function failAfter(milliseconds: number): Promise<never> {
  return new Promise((_resolve, reject) => {
    setTimeout(() => reject(new Error('The model took too long')), milliseconds)
  })
}

/** Stores the person's own answer to what a file is, and says whether that worked. */
export async function saveLabel(upload: Upload, label: PersonLabel): Promise<boolean> {
  try {
    await showSignInIfRefused(storeLabel(upload.id, label))
    uploadsBeingCorrected.delete(upload.id)

    // The list is not drawn again while a form in it has the focus.
    if (document.activeElement instanceof HTMLElement) document.activeElement.blur()

    await refresh()

    return true
  } catch (error) {
    showMessage(`That was not saved: ${describeError(error)}.`, true)

    return false
  }
}

/** Asks the person what they found instead of a file, and stores their report that it is missing. */
export async function reportMissing(request: ShownRequest): Promise<void> {
  const note = prompt('What did you find instead? You can leave this empty.', '')
  if (note === null) return

  try {
    await showSignInIfRefused(storeMissingReport(request.id, note.slice(0, MAX_NOTE_LENGTH)))
    await finishSending(request, true)
    showMessage(`Noted that the ${request.document} for ${request.town} is not there.`)
  } catch (error) {
    showMessage(`That was not saved: ${describeError(error)}.`, true)
  }
}
