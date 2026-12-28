import { env, exports } from 'cloudflare:workers'
import { beforeEach, describe, expect, it } from 'vitest'
import worker, { type Env } from '../src/index'
import type { PageState } from '../src/schemas'
import { safeFileName } from '../src/submissions'

const { STAGING, DATA, ACCESS_TOKEN, SUBMIT_PASSWORD } = env as unknown as Required<Env>
const ORIGIN = 'https://gateway.test'

const REQUEST = {
  id: 'park-ridge-2025-budget',
  town_code: '0247',
  town: 'Park Ridge',
  county: 'Bergen',
  document: '2025 adopted budget',
  link: 'https://town.test/budgets',
  is_direct_link: false,
  status: 'wanted',
}
const OTHER_REQUEST = {
  ...REQUEST,
  id: 'park-ridge-2026-budget',
  document: '2026 adopted budget',
  list_link: 'https://town.test/all',
}

function send(method: string, path: string, body?: BodyInit, headers: Record<string, string> = {}): Promise<Response> {
  return (exports as any).default.fetch(new Request(`${ORIGIN}${path}`, { method, body, headers }))
}

/** A request from the fetch session, with its token. */
function fromSession(method: string, path: string, body?: unknown): Promise<Response> {
  const headers = { authorization: `Bearer ${ACCESS_TOKEN}` }
  return send(method, path, body === undefined ? undefined : JSON.stringify(body), headers)
}

function publish(list: object): Promise<Response> {
  return fromSession('PUT', '/submissions/requests', { handled_uploads: [], ...list })
}

async function signIn(password: string): Promise<Response> {
  return send('POST', '/submit/api/sign-in', JSON.stringify({ password }), { origin: ORIGIN })
}

let cookie = ''

/** A request from the page, once its reader has signed in. */
function fromPage(method: string, operation: string, body?: BodyInit): Promise<Response> {
  return send(method, `/submit/api/${operation}`, body, { origin: ORIGIN, cookie })
}

async function sha256(text: string): Promise<string> {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text))
  return Array.from(new Uint8Array(hash), (byte) => byte.toString(16).padStart(2, '0')).join('')
}

async function sendFile(contents: string, query: Record<string, string>): Promise<Response> {
  const sent = { file_name: 'budget.pdf', sha256: await sha256(contents), ...query }
  return fromPage('PUT', `file?${new URLSearchParams(sent)}`, contents)
}

async function pageState(): Promise<PageState> {
  return (await fromPage('GET', 'state')).json()
}

beforeEach(async () => {
  for (const bucket of [STAGING, DATA]) {
    const { objects } = await bucket.list()
    if (objects.length) await bucket.delete(objects.map((object) => object.key))
  }
  await publish({ requests: [REQUEST, OTHER_REQUEST] })
  cookie = (await signIn(SUBMIT_PASSWORD)).headers.get('set-cookie')!.split(';')[0]!
})

describe('signing in', () => {
  it('refuses a wrong password', async () => {
    const response = await signIn('wrong')
    expect(response.status).toBe(401)
    expect(response.headers.has('set-cookie')).toBe(false)
  })

  it('keeps the cookie away from scripts and other sites', async () => {
    const header = (await signIn(SUBMIT_PASSWORD)).headers.get('set-cookie')
    for (const flag of ['Secure', 'HttpOnly', 'SameSite=Strict', 'Path=/']) expect(header).toContain(flag)
  })

  it.each([undefined, 'short'])('refuses everything when the password is %j', async (password) => {
    const request = new Request(`${ORIGIN}/submit/api/state`, { headers: { cookie } })
    const response = await worker.fetch(request as any, { STAGING, DATA, ACCESS_TOKEN, SUBMIT_PASSWORD: password })
    expect(response.status).toBe(503)
  })

  it.each([
    ['GET', 'state'],
    ['GET', 'file?key=incoming/any/x/budget.pdf'],
    ['PUT', 'file'],
    ['POST', 'missing'],
  ])('refuses %s %s without a valid cookie', async (method, operation) => {
    const [name, value] = cookie.split('=') as [string, string]
    const signature = value.split('.')[1]
    const cookies = ['', `${name}=`, `${name}=9999999999.${signature}`, `${name}=9999999999.${'0'.repeat(64)}`]
    for (const wrong of cookies) {
      const body = method === 'GET' ? undefined : 'x'
      const response = await send(method, `/submit/api/${operation}`, body, { origin: ORIGIN, cookie: wrong })
      expect(response.status).toBe(401)
    }
  })

  it("refuses the fetch session's token on the page, and the page's cookie elsewhere", async () => {
    expect((await fromSession('GET', '/submit/api/state')).status).toBe(401)
    expect((await send('GET', '/staging/list', undefined, { cookie })).status).toBe(401)
    expect((await send('GET', '/submissions', undefined, { cookie })).status).toBe(401)
  })

  it('refuses changes that come from another site', async () => {
    for (const origin of ['https://evil.test', 'null']) {
      const response = await send('POST', '/submit/api/missing', '{}', { origin, cookie })
      expect(response.status).toBe(403)
    }
  })
})

describe('sending files', () => {
  it('stores a file for a request, with its context', async () => {
    const name = 'Park Ridge – été 100%.pdf'
    const response = await sendFile('budget', { request_id: REQUEST.id, file_name: name })
    expect(response.status).toBe(201)

    const { uploads } = await pageState()
    expect(uploads).toHaveLength(1)
    expect(uploads[0]).toMatchObject({
      kind: 'file',
      request_id: REQUEST.id,
      file_name: name,
      link: REQUEST.link,
      sha256: await sha256('budget'),
      size: 6,
    })
    expect(uploads[0]!.key).toMatch(/^incoming\/park-ridge-2025-budget\/\d{8}T\d{6}Z-[0-9a-f]{8}\/[ -~]+\.pdf$/)
    expect(await (await STAGING.get(uploads[0]!.key))!.text()).toBe('budget')
  })

  it.each([
    ['budget.pdf', 'application/pdf', 'inline'],
    ['budget.html', 'application/octet-stream', 'attachment'],
  ])('shows %s to the person as %s, %s', async (name, type, disposition) => {
    await sendFile('contents', { file_name: name })
    const key = (await pageState()).uploads[0]!.key
    const response = await fromPage('GET', `file?${new URLSearchParams({ key })}`)

    expect(response.status).toBe(200)
    expect(response.headers.get('content-type')).toBe(type)
    expect(response.headers.get('content-disposition')).toBe(`${disposition}; filename*=UTF-8''${name}`)
    expect(response.headers.get('x-content-type-options')).toBe('nosniff')
    expect(await response.text()).toBe('contents')
  })

  it('shows only files that were sent', async () => {
    await STAGING.put('saved/1/other.pdf', 'other')
    for (const key of ['', 'saved/1/other.pdf', 'incoming/any/none/budget.pdf']) {
      const response = await fromPage('GET', `file?${new URLSearchParams({ key })}`)
      expect(response.status).toBe(404)
      await response.text()
    }
  })

  it('keeps both files when one is sent twice', async () => {
    await sendFile('first', { request_id: REQUEST.id })
    await sendFile('second', { request_id: REQUEST.id })
    expect((await pageState()).uploads).toHaveLength(2)
  })

  it('stores a file for no request in particular, with the request that was on screen', async () => {
    await sendFile('extra', { shown_request_id: REQUEST.id })
    const [upload] = (await pageState()).uploads
    expect(upload).toMatchObject({ request_id: '', shown_request_id: REQUEST.id, link: REQUEST.link })
    expect(upload!.key).toMatch(/^incoming\/any\//)
  })

  it.each([
    [422, { request_id: REQUEST.id, sha256: '0'.repeat(64) }],
    [400, { request_id: REQUEST.id, sha256: 'nonsense' }],
    [400, { request_id: '../files' }],
    [400, { file_name: '' }],
    [404, { request_id: 'unknown' }],
  ])('answers %i and stores nothing for %j', async (status, query) => {
    expect((await sendFile('budget', query)).status).toBe(status)
    expect((await STAGING.list()).objects).toEqual([])
  })

  it('refuses an empty file', async () => {
    expect((await sendFile('', {})).status).toBe(400)
  })

  it('records that a file is not there', async () => {
    const report = { request_id: REQUEST.id, note: 'Only the introduced one' }
    expect((await fromPage('POST', 'missing', JSON.stringify(report))).status).toBe(201)
    expect((await pageState()).uploads[0]).toMatchObject({ kind: 'missing', ...report })
  })
})

describe('the list', () => {
  it('shows only wanted requests and uploads not dealt with', async () => {
    const { id }: any = await (await sendFile('budget', { request_id: REQUEST.id })).json()
    await publish({ requests: [{ ...REQUEST, status: 'finished' }, OTHER_REQUEST], handled_uploads: [id] })

    const state = await pageState()
    expect(state.requests.map((request) => request.id)).toEqual([OTHER_REQUEST.id])
    expect(state.uploads).toEqual([])

    const all: any = await (await fromSession('GET', '/submissions')).json()
    expect(all.requests).toHaveLength(2)
    expect(all.uploads).toMatchObject([{ id, is_handled: true }])
    expect((await sendFile('late', { request_id: REQUEST.id })).status).toBe(404)
  })

  it.each([
    [{ requests: [REQUEST, REQUEST] }],
    [{ requests: [{ ...REQUEST, id: 'any' }] }],
    [{ requests: [{ ...REQUEST, link: 'javascript:alert(1)' }] }],
    [{ requests: [{ ...REQUEST, status: 'unknown' }] }],
    [{ requests: 'all of them' }],
  ])('refuses %j and keeps the last one', async (list) => {
    expect((await publish(list)).status).toBe(400)
    expect((await pageState()).requests).toHaveLength(2)
  })

  it('is empty before the first one is published', async () => {
    await DATA.delete('file-requests/current.json')
    expect(await pageState()).toEqual({ requests: [], uploads: [] })
  })

  it('counts a file that was put in the folder some other way', async () => {
    await STAGING.put('incoming/any/by-hand/file.pdf', 'x')
    expect((await pageState()).uploads[0]).toMatchObject({ id: 'by-hand', kind: 'file', file_name: 'file.pdf' })
  })
})

it.each([
  ['2025 Budget.pdf', '2025 Budget.pdf'],
  ['../../etc/passwd', '_.._etc_passwd'],
  ['été.pdf', 'e_te_.pdf'],
  ['...', 'file'],
  [`${'a'.repeat(200)}.pdf`, `${'a'.repeat(116)}.pdf`],
])('makes %s safe', (given, expected) => {
  expect(safeFileName(given)).toBe(expected)
})
