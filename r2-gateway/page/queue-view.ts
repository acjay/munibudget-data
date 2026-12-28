/** The list of requests beside the one on screen: those to find, then those waiting for Claude. */

import type { ShownRequest } from '../src/schemas'
import { make } from './elements'
import { allRequests, isOpen } from './state'

export function drawQueue(shown: ShownRequest | undefined): HTMLElement[] {
  const openRequests = allRequests().filter(isOpen)
  const waitingRequests = allRequests().filter((request) => !isOpen(request))
  const openList = [make('h2', { textContent: `${openRequests.length} to find` }), ...drawTowns(openRequests, shown)]
  if (waitingRequests.length === 0) return openList

  return [
    ...openList,
    make('h2', { className: 'waiting', textContent: `${waitingRequests.length} waiting for Claude` }),
    ...drawTowns(waitingRequests, shown),
  ]
}

/** Links to requests, under a heading for each run of requests from one town. */
function drawTowns(requests: ShownRequest[], shown: ShownRequest | undefined): HTMLElement[] {
  const elements: HTMLElement[] = []
  let townCode = ''
  let list = make('ul')

  for (const request of requests) {
    if (request.town_code !== townCode) {
      townCode = request.town_code
      list = make('ul')
      elements.push(make('h3', { textContent: request.town }), list)
    }

    list.append(make('li', {}, [drawLink(request, request.id === shown?.id)]))
  }

  return elements
}

function drawLink(request: ShownRequest, isShown: boolean): HTMLElement {
  const link = make('a', { href: `#${request.id}` }, [request.document])
  if (request.is_optional) link.append(make('small', { textContent: ' optional' }))
  if (isShown) link.setAttribute('aria-current', 'page')

  return link
}
