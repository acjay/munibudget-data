/**
 * The page's calls to the Worker's API, which is in src/submissions.ts.
 *
 * Every function throws an ApiError if the Worker refuses the call, and another error if it cannot be reached or its
 * answer is not what the page expects.
 */

import { z } from 'zod'
import type { Place } from '../src/labels'
import { type Excerpt, type Label, type PageState, pageStateSchema } from '../src/schemas'

// The page's security policy forbids making functions out of text, which Zod would otherwise try, to be faster.
z.config({ jitless: true })

const HTTP_UNAUTHORIZED = 401

const errorAnswerSchema = z.object({ error: z.string() })
const storedFileSchema = z.object({ id: z.string() })
const placesSchema = z.array(z.object({ code: z.string(), name: z.string(), county: z.string() })) satisfies z.ZodType<
  Place[]
>

/** What a person says that a file is. */
export type PersonLabel = Pick<Label, 'town_code' | 'kind' | 'year'>

/** A file to store, with the requests that it was sent for and that were on screen. */
export type OutgoingFile = { file: File; sha256: string; requestId?: string; shownRequestId?: string }

/** A refusal by the Worker, with its HTTP status. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message)
  }

  /** Whether the person has to sign in, for the first time or again. */
  get isSignedOut(): boolean {
    return this.status === HTTP_UNAUTHORIZED
  }
}

/** Calls an operation of the Worker's API, and gives its answer, which the caller has to check. */
async function callApi(method: 'GET' | 'POST' | 'PUT', operation: string, body?: BodyInit): Promise<unknown> {
  const response = await fetch(`api/${operation}`, { method, body })
  const answer: unknown = await response.json().catch(() => null)
  if (response.ok) return answer

  const refusal = errorAnswerSchema.safeParse(answer)
  throw new ApiError(response.status, refusal.success ? refusal.data.error : `The server answered ${response.status}`)
}

export async function signIn(password: string): Promise<void> {
  await callApi('POST', 'sign-in', JSON.stringify({ password }))
}

/** Asks for the files wanted and the files sent. */
export async function fetchState(): Promise<PageState> {
  return pageStateSchema.parse(await callApi('GET', 'state'))
}

/** Stores a file, and gives the ID of the upload. */
export async function storeFile({ file, sha256, requestId, shownRequestId }: OutgoingFile): Promise<string> {
  const query = new URLSearchParams({ file_name: file.name, sha256 })
  if (requestId) query.set('request_id', requestId)
  if (shownRequestId) query.set('shown_request_id', shownRequestId)

  return storedFileSchema.parse(await callApi('PUT', `file?${query}`, file)).id
}

/** The address of a stored file, by its key. The browser opens it if it is a PDF file, and downloads any other. */
export function fileAddress(key: string): string {
  return `api/file?${new URLSearchParams({ key })}`
}

/** Has the model guess what a stored file is. The Worker stores the guess. */
export async function identifyUpload(uploadId: string, excerpt: Excerpt): Promise<void> {
  await callApi('POST', 'identify', JSON.stringify({ upload_id: uploadId, excerpt }))
}

/** Stores a person's answer to what a file is. */
export async function storeLabel(uploadId: string, label: PersonLabel): Promise<void> {
  await callApi('POST', 'label', JSON.stringify({ upload_id: uploadId, ...label }))
}

/** Stores a person's report that a file is not where its request says. */
export async function storeMissingReport(requestId: string, note: string): Promise<void> {
  await callApi('POST', 'missing', JSON.stringify({ request_id: requestId, note }))
}

/** Loads every town and county that a file can be from. It is a file beside the page, not part of the API. */
export async function fetchPlaces(): Promise<Place[]> {
  const response = await fetch('places.json')

  return placesSchema.parse(await response.json())
}
