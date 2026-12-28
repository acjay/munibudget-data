/**
 * What an uploaded file is: whose it is, which kind of document, and of which year.
 *
 * A label is guessed by the model (identify.ts) or given by a person, whose word counts. Labels are compared with the
 * requests here, to find the one that a file answers.
 */

import type { DocumentKind, FileRequest, Label, RequestedDocument } from './schemas'

/** A place that publishes documents: a municipality, or a county, whose code ends in 00. */
export type Place = { code: string; name: string; county: string }

/** The kinds of document that each phrase in a request asks for. A request may accept more than one. */
const REQUEST_PHRASES: [phrase: string, kind: DocumentKind][] = [
  ['adopted budget', 'adopted_budget'],
  ['introduced budget', 'introduced_budget'],
  ['user-friendly budget', 'user_friendly_budget'],
  ['debt statement', 'debt_statement'],
  ['financial statement', 'financial_statement'],
  ['audit', 'audit'],
]

/** Reads a request's description, e.g. "2025 audit or Annual Financial Statement". Null if it names no known kind. */
export function readRequestedDocument(document: string): RequestedDocument | null {
  const year = document.match(/^(?<year>\d{4}) /)?.groups?.year
  const text = document.toLowerCase()
  const kinds = REQUEST_PHRASES.filter(([phrase]) => text.includes(phrase)).map(([, kind]) => kind)
  return year && kinds.length ? { year: Number(year), kinds } : null
}

/** Whether a file with this label is what the request asks for. */
export function isAnswer(label: Label, request: FileRequest): boolean {
  const wanted = readRequestedDocument(request.document)
  return (
    wanted !== null &&
    label.town_code === request.town_code &&
    label.year === wanted.year &&
    wanted.kinds.includes(label.kind)
  )
}

/**
 * The ID of the request that an upload answers, or null.
 *
 * A person's label decides. Without one, a file sent for a request answers that request, and any other file answers
 * the request that its label fits, if the model was sure of it.
 */
export function findAnsweredRequest(requestId: string, label: Label | null, requests: FileRequest[]): string | null {
  const fitting = label ? requests.filter((request) => isAnswer(label, request)) : []
  const best = fitting.find((request) => request.id === requestId) ?? fitting[0]
  if (label?.source === 'person') return best?.id ?? null

  if (requestId) return requestId

  return label?.is_sure ? (best?.id ?? null) : null
}
