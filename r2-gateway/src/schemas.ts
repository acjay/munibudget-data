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

/** The kinds of document that the pipeline reads, and "other" for anything else. */
export const documentKindSchema = z.enum([
  'adopted_budget',
  'introduced_budget',
  'user_friendly_budget',
  'debt_statement',
  'financial_statement',
  'audit',
  'other',
])

/** What a file is, as the model guesses it or a person says it. */
export const labelSchema = z.object({
  source: z.enum(['model', 'person']),

  // A municipality's code, or a county's, which ends in 00. Null if it is not known.
  town_code: z
    .string()
    .regex(/^\d{4}$/)
    .nullable(),
  kind: documentKindSchema,
  year: z.number().int().min(1990).max(2100).nullable(),

  // Whether the label counts without a person's check. A person's own label always does.
  is_sure: z.boolean(),
})

/** What the page sends of a file for the model to look at. */
export const excerptSchema = z.object({
  file_name: z.string().min(1).max(300),
  text: z.string().max(12_000),

  // The first pages as pictures, if they have too little text.
  images: z
    .array(
      z
        .string()
        .max(2_000_000)
        .regex(/^data:image\/jpeg;base64,/),
    )
    .max(3),
})

const uploadId = z.string().regex(/^[A-Za-z0-9-]{1,60}$/)

/** The page's request to have an upload identified. */
export const identifyRequestSchema = z.object({ upload_id: uploadId, excerpt: excerptSchema })

/** A person's answer to what an upload is. */
export const personLabelSchema = labelSchema.pick({ town_code: true, kind: true, year: true }).extend({
  upload_id: uploadId,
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
export type DocumentKind = z.infer<typeof documentKindSchema>
export type Label = z.infer<typeof labelSchema>
export type Excerpt = z.infer<typeof excerptSchema>
export type RequestList = z.infer<typeof requestListSchema>

/** One thing that a person has sent: a file, or a report that a file is missing. */
export type Upload = z.infer<typeof uploadMetadataSchema> & {
  id: string
  key: string
  size: number
  uploaded: string
  sha256: string | null
  is_handled: boolean
  label: Label | null

  // Whether the label fits the request that the file was sent for.
  is_as_requested: boolean

  // The ID of the request that it answers, which can differ from the one it was sent for: see labels.ts.
  answers: string | null
}

/** The year and the kinds of document that a request accepts, the usual kind first. */
export type RequestedDocument = { year: number; kinds: DocumentKind[] }

/** A request with what its description says, or null if that names no known kind of document. */
export type ShownRequest = FileRequest & { wanted: RequestedDocument | null }

/** What the page shows. A request is waiting for the fetch session when an upload answers it. */
export type PageState = { requests: ShownRequest[]; uploads: Upload[] }
