import { env, exports } from 'cloudflare:workers'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import requestList from '../../data/manual/file_requests.json'
import { type DecisionModel, identify } from '../src/identify'
import worker, { type Env } from '../src/index'
import { findAnsweredRequest, readRequestedDocument } from '../src/labels'
import type { FileRequest, Label, PageState } from '../src/schemas'

const { STAGING, DATA, ACCESS_TOKEN, SUBMIT_PASSWORD } = env as unknown as Required<Env>
const ORIGIN = 'https://gateway.test'
const EXCERPT = { file_name: 'scan0001.pdf', text: 'BOROUGH OF PARK RIDGE, COUNTY OF BERGEN', images: [] }

const REQUEST: FileRequest = {
  id: 'park-ridge-2025-budget',
  town_code: '0247',
  town: 'Park Ridge',
  county: 'Bergen',
  document: '2025 adopted budget',
  link: 'https://town.test/budgets',
  is_direct_link: false,
  is_optional: false,
  status: 'wanted',
}
const AUDIT_REQUEST: FileRequest = {
  ...REQUEST,
  id: 'park-ridge-2025-audit',
  document: '2025 audit or Annual Financial Statement',
}
const LABEL: Label = { source: 'model', town_code: '0247', kind: 'adopted_budget', year: 2025, is_sure: true }

type Questions = Record<string, { criteria: Record<string, string> }>

/** A stand-in for the model, which gives each question the answer named here, with the same probability for all. */
function modelThatSays(answers: Record<string, string>, probability = 0.97) {
  return {
    run: vi.fn(async (_model: string, { questions }: Record<string, unknown>) => ({
      model: 'clef-2',
      answers: Object.fromEntries(
        Object.keys(questions as Questions).map((id) => [
          id,
          { type: 'choice', choice: answers[id], probabilities: { [answers[id]!]: probability }, confidence: 0.9 },
        ]),
      ),
    })),
  } satisfies DecisionModel
}

const PARK_RIDGE = { county: 'Bergen', kind: 'adopted_budget', year: '2025', place: '0247' }

describe('identifying a file', () => {
  it('asks for the county first, and then for a place in it', async () => {
    const model = modelThatSays(PARK_RIDGE)
    expect(await identify(model, EXCERPT)).toEqual(LABEL)

    const [first, second] = model.run.mock.calls.map(([, input]) => input.questions as Questions)
    expect(Object.keys(first!)).toEqual(['county', 'kind', 'year'])
    expect(Object.keys(first!.county!.criteria)).toHaveLength(21)
    expect(second!.place!.criteria).toMatchObject({ '0247': 'Park Ridge Borough, Bergen County' })
    expect(second!.place!.criteria).toHaveProperty('0200', "Bergen County's own government")
    expect(second!.place!.criteria).not.toHaveProperty('0101')
  })

  it('never gives the model more options than a question can have', async () => {
    const probabilities = { Bergen: 0.3, Monmouth: 0.3, Morris: 0.2, Camden: 0.2 }
    const model = modelThatSays(PARK_RIDGE)
    model.run.mockResolvedValueOnce({
      model: 'clef-2',
      answers: {
        county: { type: 'choice', choice: 'Bergen', probabilities, confidence: 0.1 },
        kind: { type: 'choice', choice: 'audit', probabilities: { audit: 1 }, confidence: 1 },
        year: { type: 'choice', choice: '2025', probabilities: { 2025: 1 }, confidence: 1 },
      },
    })
    await identify(model, EXCERPT)
    const { place } = model.run.mock.calls[1]![1].questions as Questions
    expect(Object.keys(place!.criteria).length).toBeLessThanOrEqual(255)
    expect(place!.criteria).toHaveProperty('1301')
  })

  it.each([
    ['any answer is unlikely', modelThatSays(PARK_RIDGE, 0.7)],
    ['the place is none of those offered', modelThatSays({ ...PARK_RIDGE, place: 'none' })],
    ['the year is not clear', modelThatSays({ ...PARK_RIDGE, year: 'none' })],
    ['it is another kind of document', modelThatSays({ ...PARK_RIDGE, kind: 'other' })],
  ])('is not sure when %s', async (_reason, model) => {
    expect((await identify(model, EXCERPT)).is_sure).toBe(false)
  })

  it.each([
    ['there is no model', undefined, 503],
    ['the model fails', { run: () => Promise.reject(new Error('Out of neurons')) }, 502],
    ['the model answers something else', { run: async () => ({ response: 'Park Ridge' }) }, 502],
  ])('fails when %s', async (_reason, model, status) => {
    vi.spyOn(console, 'error').mockImplementation(() => {})
    await expect(identify(model, EXCERPT)).rejects.toMatchObject({ status })
  })
})

describe('the request that a file answers', () => {
  const requests = [REQUEST, AUDIT_REQUEST]

  it('reads every request on the real list', () => {
    const unread = requestList.requests.filter(({ document }) => !readRequestedDocument(document))
    expect(unread).toEqual([])
  })

  it.each<[string, string, Label | null, string | null]>([
    ['a sure guess', '', LABEL, REQUEST.id],
    ['either kind that a request accepts', '', { ...LABEL, kind: 'financial_statement' }, AUDIT_REQUEST.id],
    ['an unsure guess', '', { ...LABEL, is_sure: false }, null],
    ['no guess', '', null, null],
    ['another town', '', { ...LABEL, town_code: '0101' }, null],
    ['another year', '', { ...LABEL, year: 2024 }, null],
    ['an introduced budget for an adopted one', '', { ...LABEL, kind: 'introduced_budget' }, null],
    ['a file sent for a request, whatever the guess', REQUEST.id, { ...LABEL, year: 2024 }, REQUEST.id],
    ['a person who says that it is something else', REQUEST.id, { ...LABEL, source: 'person', year: 2024 }, null],
    ['a person who moves it', REQUEST.id, { ...LABEL, source: 'person', kind: 'audit' }, AUDIT_REQUEST.id],
  ])('is right for %s', (_case, requestId, label, expected) => {
    expect(findAnsweredRequest(requestId, label, requests)).toBe(expected)
  })
})

describe('the page', () => {
  let cookie = ''
  let AI: DecisionModel | undefined

  function send(method: string, path: string, body?: BodyInit, headers = {}): Promise<Response> {
    const request = new Request(`${ORIGIN}${path}`, { method, body, headers: { origin: ORIGIN, cookie, ...headers } })
    return worker.fetch(request as any, { STAGING, DATA, ACCESS_TOKEN, SUBMIT_PASSWORD, AI })
  }

  async function sendFile(requestId = ''): Promise<string> {
    const bytes = new TextEncoder().encode('a budget')
    const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))
    const sha256 = Array.from(hash, (byte) => byte.toString(16).padStart(2, '0')).join('')
    const query = new URLSearchParams({ file_name: 'scan0001.pdf', sha256, request_id: requestId })
    const headers = { origin: ORIGIN, cookie }
    const request = new Request(`${ORIGIN}/submit/api/file?${query}`, { method: 'PUT', body: bytes, headers })
    const response: Response = await (exports as any).default.fetch(request)
    return ((await response.json()) as { id: string }).id
  }

  async function onlyUpload() {
    const { uploads } = (await (await send('GET', '/submit/api/state')).json()) as PageState
    expect(uploads).toHaveLength(1)
    return uploads[0]!
  }

  beforeEach(async () => {
    for (const bucket of [STAGING, DATA]) {
      const { objects } = await bucket.list()
      if (objects.length) await bucket.delete(objects.map((object) => object.key))
    }
    const list = JSON.stringify({ requests: [REQUEST, AUDIT_REQUEST], handled_uploads: [] })
    await send('PUT', '/submissions/requests', list, { authorization: `Bearer ${ACCESS_TOKEN}` })
    const signIn = await send('POST', '/submit/api/sign-in', JSON.stringify({ password: SUBMIT_PASSWORD }))
    cookie = signIn.headers.get('set-cookie')!.split(';')[0]!
    AI = modelThatSays(PARK_RIDGE)
  })

  it('matches a file sent as any other to a request', async () => {
    const id = await sendFile()
    expect(await onlyUpload()).toMatchObject({ label: null, answers: null })

    const response = await send('POST', '/submit/api/identify', JSON.stringify({ upload_id: id, excerpt: EXCERPT }))
    expect(response.status).toBe(201)
    expect(await onlyUpload()).toMatchObject({ label: LABEL, answers: REQUEST.id })
  })

  it('says when a file is not what it was sent for', async () => {
    const id = await sendFile(AUDIT_REQUEST.id)
    await send('POST', '/submit/api/identify', JSON.stringify({ upload_id: id, excerpt: EXCERPT }))
    expect(await onlyUpload()).toMatchObject({ is_as_requested: false, answers: AUDIT_REQUEST.id })
  })

  it("keeps a person's answer over a later guess", async () => {
    const id = await sendFile()
    const answer = { upload_id: id, town_code: '0247', kind: 'audit', year: 2025 }
    expect((await send('POST', '/submit/api/label', JSON.stringify(answer))).status).toBe(201)
    await send('POST', '/submit/api/identify', JSON.stringify({ upload_id: id, excerpt: EXCERPT }))
    expect(await onlyUpload()).toMatchObject({ label: { source: 'person' }, answers: AUDIT_REQUEST.id })
  })

  it('keeps the file when it cannot be identified', async () => {
    AI = undefined
    const id = await sendFile()
    const response = await send('POST', '/submit/api/identify', JSON.stringify({ upload_id: id, excerpt: EXCERPT }))
    expect(response.status).toBe(503)
    expect(await onlyUpload()).toMatchObject({ id, label: null })
  })

  it.each([
    ['identify', { upload_id: '../x', excerpt: EXCERPT }],
    ['identify', { upload_id: 'x', excerpt: { ...EXCERPT, images: ['https://elsewhere.test/a.jpg'] } }],
    ['label', { upload_id: 'x', town_code: 'Park Ridge', kind: 'audit', year: 2025 }],
  ])('refuses a wrong request to %s', async (operation, body) => {
    expect((await send('POST', `/submit/api/${operation}`, JSON.stringify(body))).status).toBe(400)
  })

  it.each(['identify', 'label'])('refuses %s to someone who has not signed in', async (operation) => {
    cookie = ''
    expect((await send('POST', `/submit/api/${operation}`, '{}')).status).toBe(401)
  })

  it('lets only the fetch session try the model without storing anything', async () => {
    const body = JSON.stringify({ model: 'clef-flash', excerpt: EXCERPT })
    expect((await send('POST', '/submissions/identify', body)).status).toBe(401)

    const response = await send('POST', '/submissions/identify', body, { authorization: `Bearer ${ACCESS_TOKEN}` })
    expect(await response.json()).toEqual({ label: LABEL })
    expect((await STAGING.list()).objects).toEqual([])
  })
})
