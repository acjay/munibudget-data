/**
 * The data of the file submission page: the list of files wanted, and the files that a person has uploaded.
 *
 * The page's own script (public/submit/app.js) takes its types from here.
 */

import { z } from 'zod'

const id = z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/)

/** One file that the fetch session cannot download itself, so a person is asked for it. */
export const fileRequestSchema = z.strictObject({
  id: id.max(80),
  town_code: z.string().regex(/^\d{4}$/),
  town: z.string().min(1),
  county: z.string().min(1),

  // What the file is, e.g. "2025 adopted budget".
  document: z.string().min(1),

  // The closest known page to the file, or the file itself.
  link: z.url({ protocol: /^https?$/ }),
  is_direct_link: z.boolean(),

  // Anything that helps to find the file or to recognize it.
  hint: z.string().optional(),
  is_optional: z.boolean().default(false),

  // Only "wanted" files are shown. The others are kept as a record.
  status: z.enum(['wanted', 'finished', 'unavailable']),
})

/** The whole list, most wanted first, as data/manual/file_requests.json holds it and the fetch session publishes it. */
export const requestListSchema = z
  .strictObject({
    requests: z.array(fileRequestSchema),

    // The IDs of the uploads that the fetch session has dealt with.
    handled_uploads: z.array(z.string()),
  })
  .refine(({ requests }) => new Set(requests.map((request) => request.id)).size === requests.length, {
    message: 'Two requests have the same id',
  })

/** The context of an upload, given by the page and stored with the file. */
export const uploadContextSchema = z.object({
  // The request that the file answers, or null for the zone that takes any file.
  request_id: id.max(80).nullable(),

  // The request that was on screen, which hints at what a file for no request in particular is.
  shown_request_id: id.max(80).nullable(),
  file_name: z.string().min(1).max(300),
})

/** A person's report that a file is not where the request says. */
export const missingReportSchema = z.object({
  request_id: id.max(80),
  note: z.string().max(300),
})

/** How an upload's context is stored in R2, where every value is text. */
export const uploadMetadataSchema = z.object({
  kind: z.enum(['file', 'missing']),
  request_id: z.string().default(''),
  shown_request_id: z.string().default(''),
  file_name: z.string().default(''),
  link: z.string().default(''),
  note: z.string().default(''),
})

export type FileRequest = z.infer<typeof fileRequestSchema>
export type RequestList = z.infer<typeof requestListSchema>

/** One thing that a person has sent: a file, or a report that a file is missing. */
export type Upload = z.infer<typeof uploadMetadataSchema> & {
  id: string
  key: string
  size: number
  uploaded: string
  sha256: string | null
  is_handled: boolean
}

/** What the page shows. A request is waiting for the fetch session when `uploads` has one for it. */
export type PageState = { requests: FileRequest[]; uploads: Upload[] }
