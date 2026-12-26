import { env, exports } from 'cloudflare:workers'
import { beforeEach, describe, expect, it } from 'vitest'
import worker from '../src/index'
import type { Env } from '../src/index'

const { STAGING, DATA, ACCESS_TOKEN } = env as unknown as Required<Env>
const MiB = 1024 * 1024

async function sha256(data: string | Uint8Array): Promise<string> {
  const bytes = typeof data === 'string' ? new TextEncoder().encode(data) : data
  const hash = await crypto.subtle.digest('SHA-256', bytes)
  return Array.from(new Uint8Array(hash), (b) => b.toString(16).padStart(2, '0')).join('')
}

function call(
  method: string,
  path: string,
  params: Record<string, string> = {},
  init: { body?: string | Uint8Array; headers?: Record<string, string> } = {},
): Promise<Response> {
  const url = `https://gateway.test${path}?${new URLSearchParams(params)}`
  const length = init.body === undefined ? undefined : new Blob([init.body]).size
  return (exports as any).default.fetch(
    new Request(url, {
      method,
      body: init.body,
      headers: {
        authorization: `Bearer ${ACCESS_TOKEN}`,
        ...(length === undefined ? {} : { 'content-length': String(length) }),
        ...init.headers,
      },
    }),
  )
}

beforeEach(async () => {
  for (const bucket of [STAGING, DATA]) {
    const { objects } = await bucket.list()
    if (objects.length) await bucket.delete(objects.map((o) => o.key))
  }
})

describe('access', () => {
  it.each(['', 'Bearer wrong', `Basic ${ACCESS_TOKEN}`])('refuses authorization %j', async (value) => {
    const response = await call('GET', '/data/list', {}, { headers: { authorization: value } })
    expect(response.status).toBe(401)
  })

  it.each([undefined, '', 'short'])('refuses everything when the secret is %j', async (secret) => {
    const request = new Request('https://gateway.test/data/list', {
      headers: { authorization: `Bearer ${secret}` },
    })
    const response = await worker.fetch(request as any, { STAGING, DATA, ACCESS_TOKEN: secret })
    expect(response.status).toBe(503)
  })

  it.each([
    ['PUT', '/staging/object'],
    ['DELETE', '/staging/object'],
    ['POST', '/staging/upload'],
    ['DELETE', '/data/object'],
    ['DELETE', '/data/upload'],
  ])('has no %s %s', async (method, path) => {
    await STAGING.put('a', 'kept')
    await DATA.put('a', 'kept')
    const response = await call(method, path, { key: 'a' })
    expect(response.status).toBe(404)
    expect(await (await STAGING.get('a'))!.text()).toBe('kept')
    expect(await (await DATA.get('a'))!.text()).toBe('kept')
  })
})

describe('public files', () => {
  const HASH = 'a'.repeat(64)
  const OTHER_HASH = 'b'.repeat(64)

  /** Asks for a path without a token. */
  function callWithoutToken(path: string, method = 'GET'): Promise<Response> {
    return (exports as any).default.fetch(new Request(`https://gateway.test${path}`, { method }))
  }

  beforeEach(async () => {
    await DATA.put(`tables/site_files/Metuchen/${HASH}.json.gz`, 'the file')
    await DATA.put(`tables/debt/all/${HASH}.csv.gz`, 'private')
    await DATA.put(`files/${HASH}.pdf`, 'private')
    await STAGING.put(`tables/site_files/Metuchen/${OTHER_HASH}.json.gz`, 'private')
  })

  it('reads a site file without a token', async () => {
    const response = await callWithoutToken(`/public/site-files/Metuchen/${HASH}.json.gz`)
    expect(response.status).toBe(200)
    expect(await response.text()).toBe('the file')
    expect(response.headers.get('content-type')).toBe('application/gzip')
    expect(response.headers.get('content-encoding')).toBeNull()
    expect(response.headers.get('cache-control')).toContain('immutable')
  })

  it('reads a site file even when the secret is not set', async () => {
    const request = new Request(`https://gateway.test/public/site-files/Metuchen/${HASH}.json.gz`)
    const response = await worker.fetch(request as any, { STAGING, DATA })
    expect(response.status).toBe(200)
    await response.body?.cancel()
  })

  it('answers 404 for a version that is not in the data bucket', async () => {
    const response = await callWithoutToken(`/public/site-files/Metuchen/${OTHER_HASH}.json.gz`)
    expect(response.status).toBe(404)
  })

  it.each([
    `/public/site-files/Metuchen/${HASH}.csv.gz`,
    `/public/site-files/Metuchen/`,
    `/public/site-files/../debt/all/${HASH}.csv.gz`,
    `/public/site-files/..%2Fdebt%2Fall/${HASH}.json.gz`,
    `/public/site-files/a/b/${HASH}.json.gz`,
    `/public/files/${HASH}.pdf`,
    `/data/object?key=files/${HASH}.pdf`,
    `/data/object?key=tables/site_files/Metuchen/${HASH}.json.gz`,
    '/data/list?prefix=tables/site_files/',
    '/staging/list',
  ])('still needs the token for %s', async (path) => {
    expect((await callWithoutToken(path)).status).toBe(401)
  })

  it.each(['PUT', 'POST', 'DELETE'])('cannot be changed with %s', async (method) => {
    const path = `/public/site-files/Metuchen/${HASH}.json.gz`
    expect((await callWithoutToken(path, method)).status).toBe(401)
    expect((await call(method, path)).status).toBe(404)
    expect(await (await DATA.get(`tables/site_files/Metuchen/${HASH}.json.gz`))!.text()).toBe('the file')
  })
})

describe('reading', () => {
  it('reads keys with spaces and symbols', async () => {
    const key = '2026-12/raw/town/2024 Budget #1 & audit+100%.pdf'
    await STAGING.put(key, 'hello')
    const response = await call('GET', '/staging/object', { key })
    expect(response.status).toBe(200)
    expect(await response.text()).toBe('hello')
  })

  it('resumes from an offset', async () => {
    await STAGING.put('a', 'hello world')
    const response = await call('GET', '/staging/object', { key: 'a' }, { headers: { range: 'bytes=6-' } })
    expect(response.status).toBe(206)
    expect(response.headers.get('content-range')).toBe('bytes 6-10/11')
    expect(await response.text()).toBe('world')
  })

  it('refuses a range past the end', async () => {
    await STAGING.put('a', 'hello')
    const response = await call('GET', '/staging/object', { key: 'a' }, { headers: { range: 'bytes=5-' } })
    expect(response.status).toBe(416)
  })

  it('says when an object does not exist', async () => {
    expect((await call('GET', '/staging/object', { key: 'none' })).status).toBe(404)
  })

  it('lists by prefix, in pages', async () => {
    for (const key of ['x/1', 'x/2', 'x/3', 'y/1']) await STAGING.put(key, key)
    const first: any = await (await call('GET', '/staging/list', { prefix: 'x/', limit: '2' })).json()
    expect(first.objects.map((o: any) => o.key)).toEqual(['x/1', 'x/2'])
    const rest: any = await (
      await call('GET', '/staging/list', { prefix: 'x/', limit: '2', cursor: first.cursor })
    ).json()
    expect(rest.objects.map((o: any) => o.key)).toEqual(['x/3'])
    expect(rest.cursor).toBeNull()
  })
})

describe('adding', () => {
  it('stores a file whose hash matches, once', async () => {
    const key = `files/${await sha256('budget')}.pdf`
    const headers = { 'content-type': 'application/pdf' }
    const first = await call('PUT', '/data/object', { key }, { body: 'budget', headers })
    expect(first.status).toBe(201)
    const again = await call('PUT', '/data/object', { key }, { body: 'budget', headers })
    expect(again.status).toBe(200)
    expect(await again.json()).toMatchObject({ status: 'exists' })
    const stored = await DATA.get(key)
    expect(await stored!.text()).toBe('budget')
    expect(stored!.httpMetadata?.contentType).toBe('application/pdf')
  })

  it('refuses a file whose hash does not match its key', async () => {
    const key = `files/${await sha256('budget')}.pdf`
    const response = await call('PUT', '/data/object', { key }, { body: 'tampered' })
    expect(response.status).toBe(422)
    expect(await DATA.head(key)).toBeNull()
  })

  it('never overwrites derived text', async () => {
    const key = `derived/ocr/${await sha256('budget')}/tesseract-4.1.1-200dpi/p0001.txt`
    const add = async (body: string) =>
      (await call('PUT', '/data/object', { key, sha256: await sha256(body) }, { body })).status
    expect(await add('first')).toBe(201)
    expect(await add('second')).toBe(409)
    expect(await (await DATA.get(key))!.text()).toBe('first')
  })

  it('stores an empty file', async () => {
    const key = 'derived/ocr/blank-page.txt'
    const response = await call('PUT', '/data/object', { key, sha256: await sha256('') })
    expect(response.status).toBe(201)
    expect((await DATA.head(key))!.size).toBe(0)
  })

  it('stores a table under its hash', async () => {
    const key = `tables/school_outcomes/2024/${await sha256('t')}.csv.gz`
    expect((await call('PUT', '/data/object', { key }, { body: 't' })).status).toBe(201)
  })

  it.each([
    'other/a.txt',
    'files/budget.pdf',
    'incoming/files/a.pdf',
    'tables/a.csv',
    'derived/../files/a.pdf',
    'derived//a',
    'derived/a/',
  ])('refuses the key %s', async (key) => {
    const response = await call('PUT', '/data/object', { key, sha256: await sha256('x') }, { body: 'x' })
    expect(response.status).toBe(400)
    expect((await DATA.list()).objects).toEqual([])
  })
})

describe('large uploads', () => {
  const whole = new Uint8Array(5 * MiB + 1000).map((_, i) => i % 251)
  const pieces = [whole.slice(0, 5 * MiB), whole.slice(5 * MiB)]

  async function upload(key: string): Promise<Response> {
    const { uploadId }: any = await (await call('POST', '/data/upload', { key })).json()
    const parts: unknown[] = []
    for (const [i, body] of pieces.entries()) {
      const params = { key, uploadId, part: String(i + 1) }
      const response = await call('PUT', '/data/upload', params, { body })
      expect(response.status).toBe(200)
      parts.push(await response.json())
    }
    return call('POST', '/data/upload/complete', { key, uploadId }, { body: JSON.stringify(parts) })
  }

  it('joins the parts, checks the whole, and cleans up', async () => {
    const key = `files/${await sha256(whole)}.zip`
    expect((await upload(key)).status).toBe(201)
    const stored = await (await DATA.get(key))!.arrayBuffer()
    expect(await sha256(new Uint8Array(stored))).toBe(await sha256(whole))
    expect((await DATA.list({ prefix: 'incoming/' })).objects).toEqual([])
    expect(await (await call('POST', '/data/upload', { key })).json()).toMatchObject({ status: 'exists' })
  })

  it('stores nothing when the whole does not match', async () => {
    const key = `files/${await sha256('something else')}.zip`
    expect((await upload(key)).status).toBe(422)
    expect((await DATA.list()).objects).toEqual([])
  })

  it("reports an unknown upload id as the caller's mistake", async () => {
    const key = `files/${await sha256(whole)}.zip`
    const response = await call('PUT', '/data/upload', { key, uploadId: 'nope', part: '1' }, { body: 'x' })
    expect(response.status).toBe(400)
  })
})
