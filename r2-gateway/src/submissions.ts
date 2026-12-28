/**
 * The file submission page's API, and the fetch session's side of it.
 *
 * A person signs in with a password and sends the files that the fetch session cannot download. Each file is stored in
 * the staging bucket at incoming/<request ID, or "any">/<upload ID>/<file name>, with its context as metadata. Nothing
 * here overwrites or deletes an upload. The fetch session publishes the list of files wanted, and says in it which
 * uploads it has dealt with, so a request's state follows from the list and the uploads and is not stored anywhere.
 *
 * What a file is, its label, is guessed by a model or given by a person. Each label is an object of its own, at
 * upload-labels/<upload ID>/<label ID>, so that a correction overwrites nothing either.
 */

import { z } from 'zod'
import { HttpError, isSameSecret, json } from './http'
import { type DecisionModel, MODELS, identify } from './identify'
import { findAnsweredRequest, isAnswer, readRequestedDocument } from './labels'
import {
  type Label,
  type PageState,
  type RequestList,
  type Upload,
  excerptSchema,
  identifyRequestSchema,
  labelSchema,
  missingReportSchema,
  personLabelSchema,
  requestListSchema,
  uploadContextSchema,
  uploadMetadataSchema,
} from './schemas'

export type SubmissionsEnv = {
  STAGING: R2Bucket
  DATA: R2Bucket
  SUBMIT_PASSWORD?: string

  // Without it, files are stored as usual, and a person says what they are.
  AI?: DecisionModel
}

const API = '/submit/api/'
const UPLOADS = 'incoming/'
const LABELS = 'upload-labels/'

/** The folder for files that were not sent for one request. No request can have this ID: see `readList`. */
const ANY_REQUEST = 'any'

/** The one object that the fetch session can replace. */
const LIST_KEY = 'file-requests/current.json'
const MAX_LIST_BYTES = 1_000_000

/** Cloudflare refuses larger requests before they reach the Worker. */
const MAX_FILE_BYTES = 100_000_000

/** The page can be reached by anyone, so a password that could be guessed is refused. */
const MIN_PASSWORD_LENGTH = 20

const COOKIE = '__Host-submit'
const SIGNED_IN_SECONDS = 90 * 24 * 60 * 60
const SHA256 = /^[0-9a-f]{64}$/

/** Whether a path belongs to the page's API, which has its own sign-in instead of the fetch session's token. */
export function isSubmissionPath(path: string): boolean {
  return path.startsWith(API)
}

/** Answers the page's requests. Throws an HttpError if the person is not signed in or the request is not valid. */
export async function answerPage(request: Request, env: SubmissionsEnv): Promise<Response> {
  const password = env.SUBMIT_PASSWORD
  if (!password || password.length < MIN_PASSWORD_LENGTH) {
    throw new HttpError(503, `SUBMIT_PASSWORD is not set, or is under ${MIN_PASSWORD_LENGTH} characters`)
  }

  const url = new URL(request.url)

  // Another site's page could otherwise send files with the person's cookie.
  if (request.method !== 'GET' && request.headers.get('origin') !== url.origin) {
    throw new HttpError(403, 'Requests must come from the page itself')
  }

  const operation = `${request.method} ${url.pathname.slice(API.length)}`
  if (operation === 'POST sign-in') return signIn(request, password)

  if (!(await isSignedIn(request, password))) throw new HttpError(401, 'Sign in first')

  switch (operation) {
    case 'GET state':
      return json(await readPageState(env))
    case 'GET file':
      return readFile(url, env)
    case 'PUT file':
      return storeFile(request, url, env)
    case 'POST missing':
      return storeMissingReport(request, env)
    case 'POST identify':
      return identifyUpload(request, env)
    case 'POST label':
      return storePersonLabel(request, env)
    default:
      throw new HttpError(404, 'No such operation')
  }
}

// --- Signing in ------------------------------------------------------------

async function signIn(request: Request, password: string): Promise<Response> {
  const given = await parseBody(request, z.object({ password: z.string().max(500) }))
  if (!(await isSameSecret(given.password, password))) throw new HttpError(401, 'That is not the password')

  const expiry = String(Math.floor(Date.now() / 1000) + SIGNED_IN_SECONDS)
  const cookie = `${COOKIE}=${expiry}.${await sign(expiry, password)}`
  return json({ status: 'signed in' }, 200, {
    'set-cookie': `${cookie}; Path=/; Max-Age=${SIGNED_IN_SECONDS}; Secure; HttpOnly; SameSite=Strict`,
  })
}

async function isSignedIn(request: Request, password: string): Promise<boolean> {
  const cookies = (request.headers.get('cookie') ?? '').split(/;\s*/)
  const value = cookies.find((cookie) => cookie.startsWith(`${COOKIE}=`))?.slice(COOKIE.length + 1) ?? ''
  const [expiry = '', signature = ''] = value.split('.')
  if (!(await isSameSecret(signature, await sign(expiry, password)))) return false

  return Number(expiry) > Date.now() / 1000
}

/** Signs a cookie's expiry with the password, so changing the password signs everyone out. */
async function sign(expiry: string, password: string): Promise<string> {
  const encoder = new TextEncoder()
  const algorithm = { name: 'HMAC', hash: 'SHA-256' }
  const key = await crypto.subtle.importKey('raw', encoder.encode(password), algorithm, false, ['sign'])
  const signature = await crypto.subtle.sign('HMAC', key, encoder.encode(`submit:${expiry}`))
  return Array.from(new Uint8Array(signature), (byte) => byte.toString(16).padStart(2, '0')).join('')
}

// --- Files from the page ---------------------------------------------------

async function storeFile(request: Request, url: URL, env: SubmissionsEnv): Promise<Response> {
  const context = parse(uploadContextSchema, {
    request_id: url.searchParams.get('request_id') || null,
    shown_request_id: url.searchParams.get('shown_request_id') || null,
    file_name: url.searchParams.get('file_name'),
  })
  const sha256 = url.searchParams.get('sha256') ?? ''
  if (!SHA256.test(sha256)) throw new HttpError(400, 'sha256 must be 64 lowercase hex digits')

  const size = Number(request.headers.get('content-length'))
  if (!request.body || !(size > 0)) throw new HttpError(400, 'The file is empty')

  if (size > MAX_FILE_BYTES) throw new HttpError(413, 'The file is over 100 MB')

  const link = await linkOf(env, context.request_id ?? context.shown_request_id)
  if (context.request_id && link === undefined) throw new HttpError(404, 'That file is no longer wanted')

  const metadata = {
    kind: 'file',
    request_id: context.request_id ?? '',
    shown_request_id: context.shown_request_id ?? '',
    file_name: context.file_name,
    link: link ?? '',
  }
  const contentType = request.headers.get('content-type') ?? undefined
  return store(env, context.request_id, context.file_name, request.body, metadata, { sha256, contentType })
}

/**
 * Answers with a file that was sent, by its key, so that the person can look at it. Throws a 404 if there is none.
 *
 * Only a PDF file opens in the browser. Anything else is downloaded, because a file that the browser took for a web page
 * could act with the person's cookie.
 */
async function readFile(url: URL, env: SubmissionsEnv): Promise<Response> {
  const key = url.searchParams.get('key') ?? ''
  const object = key.startsWith(UPLOADS) ? await env.STAGING.get(key) : null
  if (!object) throw new HttpError(404, 'No such file')

  const isPdf = /\.pdf$/i.test(key)
  const name = key.split('/').at(-1) ?? 'file'
  return new Response(object.body, {
    headers: {
      'cache-control': 'private, no-store',
      'content-type': isPdf ? 'application/pdf' : 'application/octet-stream',

      // A key can also be from a file that was put here some other way, so its name may hold any character.
      'content-disposition': `${isPdf ? 'inline' : 'attachment'}; filename*=UTF-8''${encodeURIComponent(name)}`,
      'content-length': String(object.size),
      'x-content-type-options': 'nosniff',
    },
  })
}

async function storeMissingReport(request: Request, env: SubmissionsEnv): Promise<Response> {
  const report = await parseBody(request, missingReportSchema)
  const link = await linkOf(env, report.request_id)
  if (link === undefined) throw new HttpError(404, 'That file is no longer wanted')

  const metadata = { kind: 'missing', request_id: report.request_id, note: report.note, link }
  return store(env, report.request_id, 'missing.txt', 'Reported missing', metadata)
}

/** The link of a request that is still wanted, or undefined. */
async function linkOf(env: SubmissionsEnv, requestId: string | null): Promise<string | undefined> {
  const { requests } = await readList(env)
  return requests.find((request) => request.id === requestId && request.status === 'wanted')?.link
}

async function store(
  env: SubmissionsEnv,
  requestId: string | null,
  fileName: string,
  body: ReadableStream | string,
  metadata: Record<string, string>,
  { sha256, contentType }: { sha256?: string; contentType?: string } = {},
): Promise<Response> {
  const uploadId = makeId()
  const key = `${UPLOADS}${requestId ?? ANY_REQUEST}/${uploadId}/${safeFileName(fileName)}`

  try {
    const stored = await env.STAGING.put(key, body, {
      sha256,
      onlyIf: new Headers({ 'if-none-match': '*' }),
      httpMetadata: { contentType: contentType || 'application/octet-stream' },
      customMetadata: encodeMetadata(metadata),
    })
    if (!stored) throw new HttpError(409, 'The file could not be stored. Try again')
  } catch (error) {
    if (/sha-?256|checksum/i.test(String(error))) {
      throw new HttpError(422, 'The file was damaged on the way, so it was not stored. Try again')
    }

    throw error
  }

  return json({ status: 'stored', id: uploadId, key }, 201)
}

/** A new ID that starts with the time, so that IDs sort from the oldest to the newest. */
function makeId(): string {
  const time = new Date().toISOString().replace(/[-:]|\.\d+/g, '')
  return `${time}-${crypto.randomUUID().slice(0, 8)}`
}

/** Metadata as R2 can keep it: as HTTP headers, which cannot hold every character. */
function encodeMetadata(metadata: Record<string, string>): Record<string, string> {
  return Object.fromEntries(
    Object.entries(metadata).map(([name, value]) => [name, encodeURIComponent(value.toWellFormed())]),
  )
}

/** A file's name with only the characters that are safe in a key and on any disk, keeping its extension. */
export function safeFileName(fileName: string): string {
  const safe = fileName
    .normalize('NFKD')
    .replace(/[^A-Za-z0-9._ -]+/g, '_')
    .replace(/^[. ]+|[. ]+$/g, '')
  return safe.slice(-120).trimStart() || 'file'
}

// --- What a file is --------------------------------------------------------

/** Has the model guess what an upload is, and stores the guess. The file itself is already stored by then. */
async function identifyUpload(request: Request, env: SubmissionsEnv): Promise<Response> {
  const { upload_id, excerpt } = await parseBody(request, identifyRequestSchema)
  return storeLabel(env, upload_id, await identify(env.AI, excerpt))
}

async function storePersonLabel(request: Request, env: SubmissionsEnv): Promise<Response> {
  const { upload_id, ...answer } = await parseBody(request, personLabelSchema)
  return storeLabel(env, upload_id, { source: 'person', ...answer, is_sure: true })
}

async function storeLabel(env: SubmissionsEnv, uploadId: string, label: Label): Promise<Response> {
  // The label is in the metadata, so that listing the labels reads them all at once.
  await env.STAGING.put(`${LABELS}${uploadId}/${makeId()}`, '', {
    customMetadata: encodeMetadata({ label: JSON.stringify(label) }),
  })
  return json({ status: 'stored', label }, 201)
}

/** The label that counts for each upload, by upload ID: a person's latest one, or else the model's. */
async function readLabels(env: SubmissionsEnv): Promise<Map<string, Label>> {
  const labels = new Map<string, Label>()
  for (const object of await listAll(env.STAGING, LABELS)) {
    const uploadId = object.key.split('/')[1] ?? ''
    const label = labelSchema.safeParse(parseJson(decode(object.customMetadata?.label ?? ''))).data
    if (label && (label.source === 'person' || labels.get(uploadId)?.source !== 'person')) labels.set(uploadId, label)
  }

  return labels
}

/** For the fetch session: guesses what a file is without storing anything, to measure how good the guesses are. */
export async function tryIdentifying(request: Request, env: SubmissionsEnv): Promise<Response> {
  const { model, excerpt } = await parseBody(request, z.object({ model: z.enum(MODELS), excerpt: excerptSchema }))
  return json({ label: await identify(env.AI, excerpt, model) })
}

// --- The list and the uploads ----------------------------------------------

/** The published list, or an empty one before the first. Throws if what is stored is not a valid list. */
async function readList(env: SubmissionsEnv): Promise<RequestList> {
  const object = await env.DATA.get(LIST_KEY)
  return object ? requestListSchema.parse(await object.json()) : { requests: [], handled_uploads: [] }
}

/** Every object with a prefix, in the order of the keys, with its metadata. */
async function listAll(bucket: R2Bucket, prefix: string): Promise<R2Object[]> {
  const objects: R2Object[] = []
  let cursor: string | undefined

  do {
    const page = await bucket.list({ prefix, cursor, include: ['customMetadata'] })
    objects.push(...page.objects)
    cursor = page.truncated ? page.cursor : undefined
  } while (cursor)

  return objects
}

/** Every upload, oldest first, with its label and whether the fetch session has dealt with it. */
async function readUploads(env: SubmissionsEnv, { requests, handled_uploads }: RequestList): Promise<Upload[]> {
  const handled = new Set(handled_uploads)
  const wanted = requests.filter((request) => request.status === 'wanted')
  const [objects, labels] = await Promise.all([listAll(env.STAGING, UPLOADS), readLabels(env)])

  const uploads = objects.map((object): Upload => {
    const id = object.key.split('/')[2] ?? ''
    const pairs = Object.entries(object.customMetadata ?? {}).map(([name, value]) => [name, decode(value)])
    const parsed = uploadMetadataSchema.safeParse(Object.fromEntries(pairs))

    // A file put here some other way has no metadata. It is still an upload to deal with.
    const metadata =
      parsed.data ?? uploadMetadataSchema.parse({ kind: 'file', file_name: object.key.split('/').at(-1) })
    const label = labels.get(id) ?? null
    const sentFor = requests.find((request) => request.id === metadata.request_id)

    return {
      ...metadata,
      id,
      key: object.key,
      size: object.size,
      uploaded: object.uploaded.toISOString(),
      sha256: object.checksums.toJSON().sha256 ?? null,
      is_handled: handled.has(id),
      label,
      is_as_requested: Boolean(label && sentFor && isAnswer(label, sentFor)),
      answers: findAnsweredRequest(metadata.request_id, label, wanted),
    }
  })

  return uploads.sort((first, second) => first.uploaded.localeCompare(second.uploaded))
}

/** Parses JSON, giving undefined if it is not valid. */
function parseJson(text: string): unknown {
  try {
    return JSON.parse(text)
  } catch {
    return undefined
  }
}

function decode(value: string): string {
  try {
    return decodeURIComponent(value)
  } catch {
    return value
  }
}

/** What the page shows: the files still wanted, and the uploads that the fetch session has not dealt with yet. */
async function readPageState(env: SubmissionsEnv): Promise<PageState> {
  const list = await readList(env)
  const uploads = await readUploads(env, list)
  return {
    requests: list.requests
      .filter((request) => request.status === 'wanted')
      .map((request) => ({ ...request, wanted: readRequestedDocument(request.document) })),
    uploads: uploads.filter((upload) => !upload.is_handled),
  }
}

/** For the fetch session: the published list, and every upload. */
export async function readSubmissions(env: SubmissionsEnv): Promise<Response> {
  const list = await readList(env)
  return json({ ...list, uploads: await readUploads(env, list) })
}

/** For the fetch session: replaces the list. Throws a 400 that names the field if the new one is not valid. */
export async function publishList(request: Request, env: SubmissionsEnv): Promise<Response> {
  if (Number(request.headers.get('content-length')) > MAX_LIST_BYTES) throw new HttpError(413, 'The list is too long')

  const list = await parseBody(request, requestListSchema)
  if (list.requests.some((item) => item.id === ANY_REQUEST)) throw new HttpError(400, `"${ANY_REQUEST}" is reserved`)

  await env.DATA.put(LIST_KEY, JSON.stringify(list), { httpMetadata: { contentType: 'application/json' } })
  return json({ status: 'published', requests: list.requests.length })
}

// --- Helpers ---------------------------------------------------------------

async function parseBody<Schema extends z.ZodType>(request: Request, schema: Schema): Promise<z.infer<Schema>> {
  return parse(schema, await request.json().catch(() => null))
}

function parse<Schema extends z.ZodType>(schema: Schema, value: unknown): z.infer<Schema> {
  const parsed = schema.safeParse(value)
  if (!parsed.success) throw new HttpError(400, z.prettifyError(parsed.error))

  return parsed.data
}
