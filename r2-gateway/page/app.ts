/**
 * The file submission page: it asks a person for one file at a time, and sends the files that they drop on it.
 *
 * After a file for the request on screen is stored, the page moves on to the next request. Files dropped on the "Any
 * other files" zone are sent without moving on. A model then guesses what each file is, so that a file sent as "any
 * other" can still answer a request.
 *
 * This module starts the page. The others are:
 *
 * - state.ts: what the page knows, and which request is on screen
 * - api.ts: the calls to the Worker
 * - sending.ts: what happens when a person sends something
 * - read-document.ts: reads the first pages of a file, for the model
 * - request-view.ts, queue-view.ts, sent-files-view.ts, preview.ts and label-form.ts: the parts of the page
 * - questions.ts: which files the person is asked about
 */

import { ApiError, signIn } from './api'
import { acceptFiles } from './drop-zone'
import { byId, describeError, make, showMessage } from './elements'
import { namePlace } from './names'
import { drawPreview, preparePreview } from './preview'
import { drawQueue } from './queue-view'
import { drawRequest } from './request-view'
import { isSending, sendFiles } from './sending'
import { drawSentFiles } from './sent-files-view'
import { loadPlaces, onStateChange, refresh, shownRequest, showSignIn, uploadsBeingIdentified } from './state'

function drawPage(): void {
  const request = shownRequest()
  byId('request').replaceChildren(...drawRequest(request))
  byId('queue').replaceChildren(...drawQueue(request))
  drawSentFiles()
  drawPreview()
}

async function handleSignIn(event: SubmitEvent): Promise<void> {
  event.preventDefault()
  const passwordField = byId('password') as HTMLInputElement
  const errorText = byId('sign-in-error')
  errorText.textContent = ''
  try {
    await signIn(passwordField.value)
    passwordField.value = ''
    await refresh()
  } catch (error) {
    errorText.textContent = describeError(error)
  }
}

function listenForEvents(): void {
  byId('sign-in').addEventListener('submit', handleSignIn)
  preparePreview()
  acceptFiles(byId('any-files'), (files) => sendFiles(files, null))

  // A file dropped outside a zone would otherwise replace this page.
  window.addEventListener('dragover', (event) => event.preventDefault())
  window.addEventListener('drop', (event) => event.preventDefault())

  // The message is about the last file, so it stays when the page moves on by itself, but not when the person does.
  byId('queue').addEventListener('click', () => showMessage(''))
  window.addEventListener('hashchange', drawPage)

  // Closing the page would lose the files that are on their way, or that the model has not seen yet.
  window.addEventListener('beforeunload', (event) => {
    if (isSending() || uploadsBeingIdentified.size > 0) event.preventDefault()
  })

  // Coming back from a town's window is a good time to see what Claude has dealt with since.
  window.addEventListener('focus', () => {
    if (!byId('app').hidden && !isSending()) refresh().catch(console.error)
  })
}

/** Fills the list that the label form suggests places from. The page can do without it. */
async function suggestPlaces(): Promise<void> {
  const places = await loadPlaces()
  byId('places').replaceChildren(...places.map((place) => make('option', { value: namePlace(place) })))
}

/** Shows the page, or the sign-in form, with the reason if it is not only that the person has to sign in. */
async function showPage(): Promise<void> {
  try {
    await refresh()
  } catch (error) {
    const isExpected = error instanceof ApiError && error.isSignedOut
    if (isExpected) return

    showSignIn()
    byId('sign-in-error').textContent = describeError(error)
  }
}

onStateChange(drawPage)
listenForEvents()
suggestPlaces().catch(console.error)
showPage()
