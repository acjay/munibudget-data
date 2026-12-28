/**
 * What the page knows: the files wanted, the files sent, and which request is on screen.
 *
 * The address's hash holds the ID of the request on screen, so each request has its own address and the Back button
 * works. The other modules change the state through the functions here, and app.ts draws the page after each change.
 */

import type { Place } from '../src/labels'
import type { PageState, ShownRequest, Upload } from '../src/schemas'
import { ApiError, fetchPlaces, fetchState } from './api'
import { byId } from './elements'

/** The hash when nothing is left to find. No request has this ID. */
const DONE_HASH = 'done'

let state: PageState = { requests: [], uploads: [] }

/** Every town and county that a file can be from. Empty until they are loaded. */
let places: Place[] = []

/** The uploads that the model is looking at, or is about to, by ID. */
export const uploadsBeingIdentified = new Set<string>()

/** The uploads whose label the person has asked to change, by ID. */
export const uploadsBeingCorrected = new Set<string>()

let drawPage = (): void => {}

/** Sets the function that draws the page after a change. */
export function onStateChange(draw: () => void): void {
  drawPage = draw
}

/** Draws the page again, after a change to one of the sets above. */
export function redraw(): void {
  drawPage()
}

/** How many tasks are under way that can add files to the list, or change what is asked about them. */
let unsettledCount = 0

/** Whether files are still being sent or looked at. The list can change until then, so its questions have to wait. */
export function isUnsettled(): boolean {
  return unsettledCount > 0
}

/** Runs a task during which the list of files can change, and draws the page again once it is over. */
export async function whileUnsettled(task: () => Promise<void>): Promise<void> {
  unsettledCount += 1
  try {
    await task()
  } finally {
    unsettledCount -= 1
    drawPage()
  }
}

/** How many times the state has been asked for, so that an answer which a newer one has overtaken is dropped. */
let refreshCount = 0

/** Reads the state from the Worker. If the person has to sign in, it shows the form for that, and throws the error. */
export async function refresh(): Promise<void> {
  refreshCount += 1
  const ownCount = refreshCount
  const answer = await showSignInIfRefused(fetchState())
  if (ownCount !== refreshCount) return

  state = answer
  byId('sign-in').hidden = true
  byId('app').hidden = false
  drawPage()
}

/** Waits for a call to the API, and shows the sign-in form if it is refused because the person is signed out. */
export async function showSignInIfRefused<Answer>(call: Promise<Answer>): Promise<Answer> {
  try {
    return await call
  } catch (error) {
    if (error instanceof ApiError && error.isSignedOut) showSignIn()

    throw error
  }
}

export function showSignIn(): void {
  // An open dialog would keep the person from reaching the form.
  ;(byId('preview') as HTMLDialogElement).close()
  byId('app').hidden = true
  byId('sign-in').hidden = false
  byId('password').focus()
}

/** Loads the names of the towns and counties, and gives them. */
export async function loadPlaces(): Promise<Place[]> {
  places = await fetchPlaces()
  drawPage()

  return places
}

export function findPlace(isWanted: (place: Place) => boolean): Place | undefined {
  return places.find(isWanted)
}

/** Every request on the list, most wanted first. */
export function allRequests(): ShownRequest[] {
  return state.requests
}

export function findRequest(id: string | null): ShownRequest | undefined {
  return state.requests.find((request) => request.id === id)
}

/** The files sent, the newest first. Reports that a file is missing are left out. */
export function sentFiles(): Upload[] {
  return state.uploads.filter((upload) => upload.kind === 'file').reverse()
}

/** Everything sent that answers a request, including reports that its file is missing. */
export function uploadsFor(request: ShownRequest): Upload[] {
  return state.uploads.filter((upload) => upload.answers === request.id)
}

/** Whether nothing has been sent for a request. */
export function isOpen(request: ShownRequest): boolean {
  return uploadsFor(request).length === 0
}

/** The request on screen: the one in the address, or the most wanted if the address names none. */
export function shownRequest(): ShownRequest | undefined {
  const id = location.hash.slice(1)

  return id ? findRequest(id) : state.requests.find(isOpen)
}

/** Shows the next open request after this one in the list, starting again from the top at the end. */
export function showNext(request: ShownRequest): void {
  const position = state.requests.findIndex((candidate) => candidate.id === request.id)
  const later = [...state.requests.slice(position + 1), ...state.requests.slice(0, Math.max(position, 0))]
  location.hash = later.find(isOpen)?.id ?? DONE_HASH
  drawPage()
}
