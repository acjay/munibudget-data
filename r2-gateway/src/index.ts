/**
 * The fetch session's only way into the two R2 buckets.
 *
 * Staging can be listed and read. In the data bucket, objects can also be
 * added, but never overwritten or deleted, and an object is stored only if its
 * SHA-256 is the one the caller declared. See README.md for the requests.
 *
 * Anyone can read the files that the site is built from, without a token. They
 * are public in the repository too. Everything else needs the token.
 *
 * The exception is the file submission page (submissions.ts), where a person
 * signs in with a password and can only add files to staging's incoming/, and
 * labels that say what they are to its upload-labels/.
 */

import { HttpError, isSameSecret, json } from './http'
import {
  type SubmissionsEnv,
  answerPage,
  isSubmissionPath,
  publishList,
  readSubmissions,
  tryIdentifying,
} from './submissions'

export type Env = SubmissionsEnv & { ACCESS_TOKEN?: string }

const MIN_TOKEN_LENGTH = 32
const MAX_KEY_BYTES = 1024

/** Large uploads are assembled here, then checked, then copied to their real key. */
const INCOMING = 'incoming/'

// The path segments allowed in a new key: no empty, "." or ".." segments.
const SEGMENT = '[A-Za-z0-9_][A-Za-z0-9._=+-]*'
const FILE_KEY = /^files\/([0-9a-f]{64})\.[a-z0-9]{1,10}$/
const TABLE_KEY = new RegExp(`^tables/(?:${SEGMENT}/)+([0-9a-f]{64})\\.[a-z0-9.]{1,20}$`)
const DERIVED_KEY = new RegExp(`^derived/(?:${SEGMENT}/)+${SEGMENT}$`)
const SHA256 = /^[0-9a-f]{64}$/

/**
 * The address of a public file: the name of a town's or county's file, and the hash of one version of it. The
 * pattern allows no other characters, so an address cannot lead to any other object.
 */
const PUBLIC_PATH = /^\/public\/site-files\/(?<name>[A-Za-z0-9_-]+)\/(?<sha256>[0-9a-f]{64})\.json\.gz$/

/** A version of a public file never changes, because its address holds its hash, so it can be kept for a year. */
const PUBLIC_CACHE_CONTROL = 'public, max-age=31536000, immutable, no-transform'

export default {
  async fetch(request, env): Promise<Response> {
    try {
      const path = new URL(request.url).pathname
      if (isSubmissionPath(path)) return await answerPage(request, env)

      const publicFile = path.match(PUBLIC_PATH)?.groups
      if (request.method === 'GET' && publicFile) return await readPublicFile(env.DATA, publicFile)

      await authorize(request, env)
      return await route(request, env)
    } catch (error) {
      if (error instanceof HttpError) return json({ error: error.message }, error.status)
      console.error(error)
      return json({ error: 'Internal error' }, 500)
    }
  },
} satisfies ExportedHandler<Env>

async function authorize(request: Request, env: Env): Promise<void> {
  if (!env.ACCESS_TOKEN || env.ACCESS_TOKEN.length < MIN_TOKEN_LENGTH) {
    throw new HttpError(503, `ACCESS_TOKEN is not set, or is under ${MIN_TOKEN_LENGTH} characters`)
  }
  const given = request.headers.get('authorization')?.match(/^Bearer (.+)$/i)?.[1] ?? ''
  if (!(await isSameSecret(given, env.ACCESS_TOKEN))) throw new HttpError(401, 'Wrong or missing token')
}

function route(request: Request, env: Env): Promise<Response> {
  const url = new URL(request.url)
  switch (`${request.method} ${url.pathname}`) {
    case 'GET /staging/list':
      return list(env.STAGING, url)
    case 'GET /data/list':
      return list(env.DATA, url)
    case 'GET /staging/object':
      return read(env.STAGING, url, request)
    case 'GET /data/object':
      return read(env.DATA, url, request)
    case 'PUT /data/object':
      return add(env.DATA, url, request)
    case 'POST /data/upload':
      return startUpload(env.DATA, url, request)
    case 'PUT /data/upload':
      return uploadPart(env.DATA, url, request)
    case 'POST /data/upload/complete':
      return completeUpload(env.DATA, url, request)
    case 'GET /submissions':
      return readSubmissions(env)
    case 'PUT /submissions/requests':
      return publishList(request, env)
    case 'POST /submissions/identify':
      return tryIdentifying(request, env)
    default:
      throw new HttpError(404, 'No such operation')
  }
}

// --- Reading ---------------------------------------------------------------

async function list(bucket: R2Bucket, url: URL): Promise<Response> {
  const limit = Number(url.searchParams.get('limit') ?? 1000)
  if (!Number.isInteger(limit) || limit < 1 || limit > 1000) {
    throw new HttpError(400, 'limit must be 1 to 1000')
  }
  const page = await bucket.list({
    prefix: url.searchParams.get('prefix') ?? undefined,
    cursor: url.searchParams.get('cursor') ?? undefined,
    limit,
  })
  return json({ objects: page.objects.map(describe), cursor: page.truncated ? page.cursor : null })
}

async function read(bucket: R2Bucket, url: URL, request: Request): Promise<Response> {
  const key = param(url, 'key')
  const range = parseRange(request.headers.get('range'))
  const known = range === undefined ? null : await bucket.head(key)
  if (known && range! >= known.size) throw new HttpError(416, 'The range starts after the end')
  const object = await bucket.get(key, range === undefined ? {} : { range: { offset: range } })
  if (!object) throw new HttpError(404, 'No such object')

  const headers = new Headers({
    // no-transform keeps Cloudflare from recompressing: callers check the bytes.
    'cache-control': 'no-store, no-transform',
    'content-type': object.httpMetadata?.contentType ?? 'application/octet-stream',
    'content-disposition': 'attachment',
    'x-content-type-options': 'nosniff',
    etag: object.httpEtag,
  })
  const start = range ?? 0
  if (start > 0) headers.set('content-range', `bytes ${start}-${object.size - 1}/${object.size}`)
  headers.set('content-length', String(object.size - start))
  return new Response(object.body, { status: start > 0 ? 206 : 200, headers })
}

/** Answers with one version of a file that the site is built from, still gzipped. Throws a 404 if there is none. */
async function readPublicFile(bucket: R2Bucket, { name, sha256 }: Record<string, string>): Promise<Response> {
  const object = await bucket.get(`tables/site_files/${name}/${sha256}.json.gz`)
  if (!object) throw new HttpError(404, 'No such file')

  return new Response(object.body, {
    headers: {
      'cache-control': PUBLIC_CACHE_CONTROL,
      'content-type': 'application/gzip',
      'content-length': String(object.size),
      'x-content-type-options': 'nosniff',
      etag: object.httpEtag,
    },
  })
}

/** Only "from here to the end", which is what resuming a download needs. */
function parseRange(header: string | null): number | undefined {
  if (header === null) return undefined
  const start = header.match(/^bytes=(\d+)-$/)?.[1]
  if (start === undefined) throw new HttpError(416, 'Only ranges like bytes=1000- are supported')
  return Number(start)
}

// --- Adding ----------------------------------------------------------------

async function add(bucket: R2Bucket, url: URL, request: Request): Promise<Response> {
  const { key, sha256 } = target(url)
  const existing = await findExisting(bucket, key, sha256)
  if (existing) return existing
  const body = bodyOf(request)
  return store(bucket, key, sha256, body, request.headers.get('content-type'))
}

async function startUpload(bucket: R2Bucket, url: URL, request: Request): Promise<Response> {
  const { key, sha256 } = target(url)
  const existing = await findExisting(bucket, key, sha256)
  if (existing) return existing
  const contentType = request.headers.get('content-type') ?? undefined
  const upload = await bucket.createMultipartUpload(INCOMING + key, {
    httpMetadata: { contentType },
  })
  return json({ status: 'started', uploadId: upload.uploadId }, 201)
}

async function uploadPart(bucket: R2Bucket, url: URL, request: Request): Promise<Response> {
  const { key } = target(url)
  const part = Number(param(url, 'part'))
  if (!Number.isInteger(part) || part < 1 || part > 10_000) {
    throw new HttpError(400, 'part must be 1 to 10000')
  }
  const upload = bucket.resumeMultipartUpload(INCOMING + key, param(url, 'uploadId'))
  const body = bodyOf(request)
  return json(await clientErrors(() => upload.uploadPart(part, body)))
}

async function completeUpload(bucket: R2Bucket, url: URL, request: Request): Promise<Response> {
  const { key, sha256 } = target(url)
  const uploadId = param(url, 'uploadId')
  const parts = await readParts(request)
  const incoming = INCOMING + key

  await clientErrors(() => bucket.resumeMultipartUpload(incoming, uploadId).complete(parts))
  try {
    const whole = await bucket.get(incoming)
    if (!whole) throw new HttpError(409, 'The upload disappeared before it was checked; start again')
    // R2 cannot check a whole-file hash on a multipart upload, but does on this copy.
    return await store(bucket, key, sha256, whole.body, whole.httpMetadata?.contentType ?? null)
  } finally {
    // The gateway's only delete: its own temporary object, never a stored one.
    await bucket.delete(incoming)
  }
}

/** R2 checks the hash as it stores the object, and stores nothing on a mismatch. */
async function store(
  bucket: R2Bucket,
  key: string,
  sha256: string,
  body: ReadableStream | Uint8Array,
  contentType: string | null,
): Promise<Response> {
  let stored: R2Object | null
  try {
    stored = await bucket.put(key, body, {
      sha256,
      onlyIf: new Headers({ 'if-none-match': '*' }),
      httpMetadata: { contentType: contentType ?? 'application/octet-stream' },
    })
  } catch (error) {
    if (/sha-?256|checksum/i.test(String(error))) {
      throw new HttpError(422, "The file's SHA-256 is not the one given; nothing was stored")
    }
    throw error
  }
  if (stored) return json({ status: 'stored', object: describe(stored) }, 201)
  // Another request stored this key first.
  const existing = await findExisting(bucket, key, sha256)
  if (existing) return existing
  throw new HttpError(409, 'The object could not be stored; try again')
}

/** Same contents: nothing to do. Different contents: refuse, never overwrite. */
async function findExisting(bucket: R2Bucket, key: string, sha256: string): Promise<Response | null> {
  const object = await bucket.head(key)
  if (!object) return null
  if (object.checksums.toJSON().sha256 !== sha256) {
    throw new HttpError(409, 'An object with other contents, or no recorded SHA-256, has this key')
  }
  return json({ status: 'exists', object: describe(object) })
}

/** The key to write and the SHA-256 its contents must have. */
function target(url: URL): { key: string; sha256: string } {
  const key = param(url, 'key')
  if (new TextEncoder().encode(INCOMING + key).length > MAX_KEY_BYTES) {
    throw new HttpError(400, 'key is too long')
  }
  const named = (FILE_KEY.exec(key) ?? TABLE_KEY.exec(key))?.[1]
  const given = url.searchParams.get('sha256')
  if (given !== null && !SHA256.test(given)) {
    throw new HttpError(400, 'sha256 must be 64 lowercase hex digits')
  }
  if (named) {
    if (given !== null && given !== named) throw new HttpError(400, "sha256 differs from the key's")
    return { key, sha256: named }
  }
  if (!DERIVED_KEY.test(key)) {
    throw new HttpError(
      400,
      'key must be files/<sha256>.<ext>, tables/<table>/<partition>/<sha256>.<ext> or derived/<path>',
    )
  }
  if (given === null) throw new HttpError(400, 'derived/ keys need a sha256 parameter')
  return { key, sha256: given }
}

// --- Helpers ---------------------------------------------------------------

function param(url: URL, name: string): string {
  const value = url.searchParams.get(name)
  if (!value) throw new HttpError(400, `Missing ${name}`)
  return value
}

/** An empty file is allowed: some OCR pages are blank. */
function bodyOf(request: Request): ReadableStream | Uint8Array {
  if (!request.body) return new Uint8Array(0)
  // R2 needs to know a stream's length before it starts.
  if (!request.headers.has('content-length')) throw new HttpError(411, 'Content-Length is required')
  return request.body
}

async function readParts(request: Request): Promise<R2UploadedPart[]> {
  const parts: unknown = await request.json().catch(() => null)
  const valid =
    Array.isArray(parts) &&
    parts.length > 0 &&
    parts.every((p) => Number.isInteger(p?.partNumber) && typeof p?.etag === 'string')
  if (!valid) throw new HttpError(400, 'The body must be a list of {partNumber, etag}')
  return parts
}

/** A bad upload id, part or etag is the caller's mistake; pass on what R2 said. */
async function clientErrors<T>(action: () => Promise<T>): Promise<T> {
  try {
    return await action()
  } catch (error) {
    throw new HttpError(400, error instanceof Error ? error.message : String(error))
  }
}

function describe(object: R2Object) {
  return {
    key: object.key,
    size: object.size,
    uploaded: object.uploaded.toISOString(),
    sha256: object.checksums.toJSON().sha256 ?? null,
  }
}
