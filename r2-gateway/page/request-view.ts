/** The main part of the page: the request on screen, with its link and the zone that its file is dropped on. */

import type { ShownRequest, Upload } from '../src/schemas'
import { acceptFiles } from './drop-zone'
import { make } from './elements'
import { reportMissing, sendFiles } from './sending'
import { allRequests, isOpen, showNext, uploadsFor } from './state'

/** The window that a town's page opens in, which leaves room to see this page behind it. */
const TOWN_WINDOW = 'noopener,noreferrer,width=1100,height=850'

/** The request on screen, or what to do when there is none. */
export function drawRequest(request: ShownRequest | undefined): HTMLElement[] {
  if (!request) return [drawDone()]

  const hint = request.hint ? [make('p', { textContent: request.hint })] : []
  const sent = uploadsFor(request).map((upload) =>
    make('p', { className: 'town', textContent: describeUpload(upload) }),
  )

  return [
    make('div', {}, [
      make('p', { className: 'town', textContent: `${request.town}, ${request.county} County` }),
      make('h1', { textContent: request.document + (request.is_optional ? ' (optional)' : '') }),
    ]),
    ...hint,
    ...sent,
    drawActions(request),
    make('p', { className: 'address', textContent: request.link }),
    drawDropZone(request),
  ]
}

/** The link to the closest known page, and the buttons for a person who has no file to send. */
function drawActions(request: ShownRequest): HTMLElement {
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

  return make('div', { className: 'actions' }, [
    link,
    make('button', { type: 'button', textContent: 'Skip for now', onclick: () => showNext(request) }),
    make('button', { type: 'button', textContent: 'It is not there', onclick: () => reportMissing(request) }),
  ])
}

function drawDropZone(request: ShownRequest): HTMLElement {
  const zone = make('div', { className: 'drop-zone' }, [
    make('strong', { textContent: `Drop the ${request.document} here` }),
    make('button', { type: 'button', className: 'choose', textContent: 'Choose a file' }),
    make('input', { type: 'file', multiple: true, hidden: true }),
  ])
  acceptFiles(zone, (files) => sendFiles(files, request))

  return zone
}

/** What has already been sent for the request on screen. */
function describeUpload(upload: Upload): string {
  if (upload.kind === 'missing') return `You said it is not there.${upload.note ? ` “${upload.note}”` : ''}`

  return `You sent ${upload.file_name}. If it was the wrong file, send the right one here too.`
}

/** What the page shows when everything is sent, or when the request in its address is no longer on the list. */
function drawDone(): HTMLElement {
  const nextRequest = allRequests().find(isOpen)
  if (!nextRequest) {
    return make('div', {}, [
      make('h1', { textContent: 'Nothing more to find' }),
      make('p', { textContent: 'Tell the Claude session that the files are ready to be read in.' }),
    ])
  }

  return make('div', {}, [
    make('h1', { textContent: 'That file is no longer wanted' }),
    make('a', { href: `#${nextRequest.id}`, textContent: 'Show the next one' }),
  ])
}
