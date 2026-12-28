/**
 * The file submission page: it asks a person for one file at a time, and sends the files that they drop on it.
 *
 * The address's hash holds the ID of the request on screen, so each request has its own address and the Back button
 * works. After a file for the request is stored, the page moves on to the next one. Files dropped on the "Any other
 * files" zone are sent without moving on.
 */

/** @typedef {import('../../src/schemas').FileRequest} FileRequest */
/** @typedef {import('../../src/schemas').Upload} Upload */
/** @typedef {import('../../src/schemas').PageState} PageState */

/** The size of the window that a town's page opens in, which leaves room to see this page behind it. */
const TOWN_WINDOW = 'noopener,noreferrer,width=1100,height=850'

/** Cloudflare refuses larger requests. */
const MAX_FILE_BYTES = 100_000_000

/** @type {PageState} */
let state = { requests: [], uploads: [] }

/** How many files are on their way, so that closing the page can be questioned. */
let sendingCount = 0

/** @param {string} id */
function byId(id) {
  const found = document.getElementById(id)
  if (!found) throw new Error(`No #${id} in the page`)

  return found
}

/**
 * Makes an element. Text is always added as text, never as HTML, because some of it comes from outside.
 *
 * @template {keyof HTMLElementTagNameMap} Tag
 * @param {Tag} tag
 * @param {Record<string, unknown>} [properties]
 * @param {(Node | string)[]} [children]
 */
function make(tag, properties = {}, children = []) {
  const element = Object.assign(document.createElement(tag), properties)
  element.append(...children)
  return element
}

// --- The Worker's API ------------------------------------------------------

/** An error that the Worker answered with. */
class ApiError extends Error {
  /**
   * @param {number} status
   * @param {string} message
   */
  constructor(status, message) {
    super(message)
    this.status = status
  }
}

/**
 * Calls one of the operations in src/submissions.ts, and gives its answer. Throws an ApiError if it is refused, after
 * showing the sign-in form if the person has to sign in again.
 *
 * @param {string} method
 * @param {string} operation
 * @param {BodyInit} [body]
 */
async function callApi(method, operation, body) {
  const response = await fetch(`api/${operation}`, { method, body })
  const answer = await response.json().catch(() => ({}))
  if (response.ok) return answer

  if (response.status === 401) showSignIn()
  throw new ApiError(response.status, answer.error ?? `The server answered ${response.status}`)
}

/** How many times the state has been asked for, so that an answer which a newer one has overtaken is dropped. */
let refreshCount = 0

async function refresh() {
  refreshCount += 1
  const count = refreshCount
  const answer = await callApi('GET', 'state')
  if (count !== refreshCount) return

  state = answer
  byId('sign-in').hidden = true
  byId('app').hidden = false
  render()
}

function showSignIn() {
  byId('app').hidden = true
  byId('sign-in').hidden = false
  byId('password').focus()
}

// --- Which request is on screen --------------------------------------------

/** @param {FileRequest} request */
function uploadsFor(request) {
  return state.uploads.filter((upload) => upload.request_id === request.id)
}

/** The requests that nothing has been sent for, most wanted first. */
function openRequests() {
  return state.requests.filter((request) => uploadsFor(request).length === 0)
}

/** @returns {FileRequest | undefined} */
function shownRequest() {
  const id = location.hash.slice(1)
  return id ? state.requests.find((request) => request.id === id) : openRequests()[0]
}

/**
 * Shows the next open request after this one in the list, starting again from the top at the end.
 *
 * @param {FileRequest} request
 */
function showNext(request) {
  const position = state.requests.indexOf(request)
  const later = [...state.requests.slice(position + 1), ...state.requests.slice(0, position)]
  const next = later.find((candidate) => uploadsFor(candidate).length === 0)
  location.hash = next?.id ?? 'done'
  render()
}

// --- Sending ---------------------------------------------------------------

/**
 * @param {string} text
 * @param {boolean} [isError]
 */
function showMessage(text, isError = false) {
  const message = byId('message')
  message.textContent = text
  message.classList.toggle('error', isError)
}

/** @param {File} file */
async function hashOf(file) {
  const hash = await crypto.subtle.digest('SHA-256', await file.arrayBuffer())
  return Array.from(new Uint8Array(hash), (byte) => byte.toString(16).padStart(2, '0')).join('')
}

/**
 * Sends files one after another. Moves on to the next request only if they were for the one that is still on screen,
 * and all of them arrived.
 *
 * @param {File[]} files
 * @param {FileRequest | null} request What the files are for, or null for the zone that takes any file.
 */
async function sendFiles(files, request) {
  const shownId = shownRequest()?.id
  const sent = []
  const failures = []

  for (const file of files) {
    showMessage(`Sending ${file.name}…`)
    sendingCount += 1
    try {
      if (file.size > MAX_FILE_BYTES) throw new Error('it is over 100 MB, so attach it to the Claude session instead')

      const query = new URLSearchParams({ file_name: file.name, sha256: await hashOf(file) })
      if (request) query.set('request_id', request.id)
      if (shownId) query.set('shown_request_id', shownId)
      await callApi('PUT', `file?${query}`, file)
      sent.push(file.name)
    } catch (error) {
      failures.push(`${file.name} was not sent: ${error instanceof Error ? error.message : error}.`)
    } finally {
      sendingCount -= 1
    }
  }

  await finishSending(request, sent.length > 0 && failures.length === 0)
  const target = request ? ` for ${request.town}, ${request.document}` : ''
  const received = sent.length ? [`Received ${sent.join(', ')}${target}.`] : []
  showMessage([...received, ...failures].join(' '), failures.length > 0)
}

/**
 * Reads the new state, and shows the next request if this one is done and still on screen.
 *
 * @param {FileRequest | null} request
 * @param {boolean} isDone
 */
async function finishSending(request, isDone) {
  const wasShown = request !== null && shownRequest()?.id === request.id

  // The files are already stored, so a failure here only leaves the lists out of date.
  await refresh().catch(() => {})
  const current = state.requests.find((candidate) => candidate.id === request?.id)
  if (wasShown && isDone && current) showNext(current)
}

/** @param {FileRequest} request */
async function reportMissing(request) {
  const note = prompt('What did you find instead? You can leave this empty.', '')
  if (note === null) return

  try {
    await callApi('POST', 'missing', JSON.stringify({ request_id: request.id, note: note.slice(0, 300) }))
    await finishSending(request, true)
    showMessage(`Noted that the ${request.document} for ${request.town} is not there.`)
  } catch (error) {
    showMessage(`That was not saved: ${error instanceof Error ? error.message : error}.`, true)
  }
}

/**
 * Lets files be dropped on a zone, or chosen with its button.
 *
 * @param {HTMLElement} zone
 * @param {(files: File[]) => void} onFiles
 */
function acceptFiles(zone, onFiles) {
  const input = /** @type {HTMLInputElement} */ (zone.querySelector('input'))
  zone.querySelector('.choose')?.addEventListener('click', () => input.click())
  input.addEventListener('change', () => {
    onFiles([...(input.files ?? [])])
    input.value = ''
  })

  zone.addEventListener('dragover', () => zone.classList.add('is-over'))
  zone.addEventListener('dragleave', (event) => {
    // Moving over something inside the zone is not leaving it.
    if (!zone.contains(/** @type {Node | null} */ (event.relatedTarget))) zone.classList.remove('is-over')
  })
  zone.addEventListener('drop', (event) => {
    zone.classList.remove('is-over')
    const files = [...(event.dataTransfer?.files ?? [])]
    if (files.length) onFiles(files)
    else showMessage('That was not a file. Drag the file itself, from your downloads folder.', true)
  })
}

// --- Drawing ---------------------------------------------------------------

function render() {
  const request = shownRequest()
  byId('request').replaceChildren(...(request ? requestView(request) : [doneView()]))
  byId('queue').replaceChildren(...queueView(request))

  const uploads = state.uploads.filter((upload) => !upload.request_id)
  const lines = uploads.map((upload) => make('li', { textContent: `${upload.file_name}: waiting for Claude` }))
  byId('any-uploads').replaceChildren(...lines)
}

/** @param {FileRequest} request */
function requestView(request) {
  const link = make('a', {
    className: 'button primary',
    href: request.link,
    target: '_blank',
    rel: 'noopener noreferrer',
    textContent: request.is_direct_link ? 'Open the file' : 'Open the page to look on',
  })
  link.addEventListener('click', (event) => {
    // A click with a modifier key keeps its usual meaning, such as opening a tab.
    if (event.metaKey || event.ctrlKey || event.shiftKey) return

    event.preventDefault()
    window.open(request.link, '_blank', TOWN_WINDOW)
  })

  const zone = make('div', { className: 'drop-zone' }, [
    make('strong', { textContent: `Drop the ${request.document} here` }),
    make('button', { type: 'button', className: 'choose', textContent: 'Choose a file' }),
    make('input', { type: 'file', multiple: true, hidden: true }),
  ])
  acceptFiles(zone, (files) => sendFiles(files, request))

  const skip = make('button', { type: 'button', textContent: 'Skip for now', onclick: () => showNext(request) })
  const missing = make('button', {
    type: 'button',
    textContent: 'It is not there',
    onclick: () => reportMissing(request),
  })

  return [
    make('div', {}, [
      make('p', { className: 'town', textContent: `${request.town}, ${request.county} County` }),
      make('h1', { textContent: request.document + (request.is_optional ? ' (optional)' : '') }),
    ]),
    ...(request.hint ? [make('p', { textContent: request.hint })] : []),
    ...uploadsFor(request).map((upload) => make('p', { className: 'town', textContent: describe(upload) })),
    make('div', { className: 'actions' }, [link, skip, missing]),
    make('p', { className: 'address', textContent: request.link }),
    zone,
  ]
}

/** @param {Upload} upload */
function describe(upload) {
  if (upload.kind === 'missing') return `You said it is not there.${upload.note ? ` “${upload.note}”` : ''}`

  return `You sent ${upload.file_name}. If it was the wrong file, send the right one here too.`
}

function doneView() {
  const isEverythingSent = openRequests().length === 0
  return make('div', {}, [
    make('h1', { textContent: isEverythingSent ? 'Nothing more to find' : 'That file is no longer wanted' }),
    isEverythingSent
      ? make('p', { textContent: 'Tell the Claude session that the files are ready to be read in.' })
      : make('a', { href: `#${openRequests()[0]?.id}`, textContent: 'Show the next one' }),
  ])
}

/** @param {FileRequest | undefined} shown */
function queueView(shown) {
  const open = openRequests()
  const waiting = state.requests.filter((request) => !open.includes(request))

  return [
    make('h2', { textContent: `${open.length} to find` }),
    ...queueLists(open, shown),
    ...(waiting.length
      ? [
          make('h2', { className: 'waiting', textContent: `${waiting.length} waiting for Claude` }),
          ...queueLists(waiting, shown),
        ]
      : []),
  ]
}

/**
 * Links to requests, under a heading for each run of requests from one town.
 *
 * @param {FileRequest[]} requests
 * @param {FileRequest | undefined} shown
 */
function queueLists(requests, shown) {
  /** @type {HTMLElement[]} */
  const views = []
  let townCode = ''
  let list = make('ul')

  for (const request of requests) {
    if (request.town_code !== townCode) {
      townCode = request.town_code
      list = make('ul')
      views.push(make('h3', { textContent: request.town }), list)
    }

    const link = make('a', { href: `#${request.id}` }, [request.document])
    if (request.is_optional) link.append(make('small', { textContent: ' optional' }))
    if (request.id === shown?.id) link.setAttribute('aria-current', 'page')
    list.append(make('li', {}, [link]))
  }

  return views
}

// --- Starting --------------------------------------------------------------

byId('sign-in').addEventListener('submit', async (event) => {
  event.preventDefault()
  const field = /** @type {HTMLInputElement} */ (byId('password'))
  const error = byId('sign-in-error')
  error.textContent = ''
  try {
    await callApi('POST', 'sign-in', JSON.stringify({ password: field.value }))
    field.value = ''
    await refresh()
  } catch (problem) {
    error.textContent = problem instanceof Error ? problem.message : String(problem)
  }
})

acceptFiles(byId('any-files'), (files) => sendFiles(files, null))

// A file dropped outside a zone would otherwise replace this page.
for (const name of ['dragover', 'drop']) window.addEventListener(name, (event) => event.preventDefault())

// The message is about the last file, so it stays when the page moves on by itself, but not when the person does.
byId('queue').addEventListener('click', () => showMessage(''))
window.addEventListener('hashchange', render)

window.addEventListener('beforeunload', (event) => {
  if (sendingCount > 0) event.preventDefault()
})

// Coming back from a town's window is a good time to see what Claude has dealt with since.
window.addEventListener('focus', () => {
  if (!byId('app').hidden && sendingCount === 0) refresh().catch(() => {})
})

refresh().catch((error) => {
  if (error instanceof ApiError && error.status === 401) return

  showSignIn()
  byId('sign-in-error').textContent = error instanceof Error ? error.message : String(error)
})
