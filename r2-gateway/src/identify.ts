/**
 * Guesses what an uploaded file is, with a decision model: a model that picks from the options it is given, and says
 * how likely each one is.
 *
 * The page sends the file's name and the text of its first pages, or pictures of them if they have no text. The model
 * is asked twice, because one question can have at most 255 options and New Jersey has 564 municipalities: first for
 * the county, the kind of document and the year, and then for the place among those of the likeliest counties.
 */

import { z } from 'zod'
import places from '../public/submit/places.json'
import { HttpError } from './http'
import type { Place } from './labels'
import { type DocumentKind, type Excerpt, type Label, documentKindSchema } from './schemas'

/** The part of the Workers AI binding that this uses. Tests give a stand-in. */
export type DecisionModel = { run(model: string, input: Record<string, unknown>): Promise<unknown> }

/** The models to choose from. Clef 2 is the more accurate, and Clef-flash costs about a sixth as much. */
export const MODELS = ['clef-2', 'clef-flash'] as const
export type ModelName = (typeof MODELS)[number]

/** A guess counts without a person's check only if each of its parts is at least this likely. */
const MIN_PROBABILITY = 0.8

/** The second question covers the counties that are at least this likely, up to a number of them. */
const MIN_COUNTY_PROBABILITY = 0.05
const MAX_COUNTIES = 3

const FIRST_YEAR = 2015
const NONE = 'none'

const KIND_DESCRIPTIONS: Record<DocumentKind, string> = {
  adopted_budget: 'The full budget on the state form, as adopted or approved, with numbered sheets',
  introduced_budget: 'The full budget on the state form as introduced, before its public hearing and adoption',
  user_friendly_budget: 'The "User Friendly Budget", the short summary for residents',
  debt_statement: 'The Annual Debt Statement, with gross and net debt',
  financial_statement: 'The unaudited Annual Financial Statement (AFS) on the state form',
  audit: "The independent auditor's report of audit",
  other: 'Anything else, such as a presentation, an ordinance, a tax rate sheet or a school budget',
}

const choiceSchema = z.object({
  choice: z.string(),
  probabilities: z.record(z.string(), z.number()),
})

type Question = { type: 'choice'; instructions: string; criteria: Record<string, string> }

/**
 * Asks the model one or more questions about a file.
 * API: https://developers.cloudflare.com/workers-ai/models/clef-2/
 *
 * Throws a 502 if the model cannot be reached, has used up its daily allowance, or gives an unexpected answer.
 */
async function ask<Id extends string>(
  ai: DecisionModel,
  model: ModelName,
  excerpt: Excerpt,
  questions: Record<Id, Question>,
): Promise<Record<Id, z.infer<typeof choiceSchema>>> {
  try {
    const answer = await ai.run(`@cf/cloudflare/${model}`, {
      model,
      state: { file_name: excerpt.file_name, text_of_first_pages: excerpt.text },
      images: excerpt.images,
      questions,
    })
    const ids = Object.keys(questions) as Id[]
    const shape = Object.fromEntries(ids.map((id) => [id, choiceSchema])) as Record<Id, typeof choiceSchema>
    return z.object({ answers: z.object(shape) }).parse(answer).answers as Record<Id, z.infer<typeof choiceSchema>>
  } catch (error) {
    console.error(error)
    throw new HttpError(502, 'The file could not be identified')
  }
}

/** Guesses a file's label. Throws an HttpError if the model gives no answer. */
export async function identify(
  ai: DecisionModel | undefined,
  excerpt: Excerpt,
  model: ModelName = 'clef-2',
): Promise<Label> {
  if (!ai) throw new HttpError(503, 'No model is connected')

  const lastYear = new Date().getUTCFullYear() + 1
  const years = Array.from({ length: lastYear - FIRST_YEAR + 1 }, (_, index) => String(FIRST_YEAR + index))
  const counties = [...new Set(places.map((place) => place.county))]

  const first = await ask(ai, model, excerpt, {
    county: {
      type: 'choice',
      instructions: 'This is a public document of a New Jersey municipality or county. Which county is it in?',
      criteria: Object.fromEntries(counties.map((county) => [county, `${county} County`])),
    },
    kind: {
      type: 'choice',
      instructions: 'Which kind of document is it?',
      criteria: KIND_DESCRIPTIONS,
    },
    year: {
      type: 'choice',
      instructions:
        'Which year does it cover? For a budget, the year of the budget. For a debt statement, a financial statement ' +
        'or an audit, the year that ended, not the later year in which it was signed. For a fiscal year that spans ' +
        'two calendar years, the later one.',
      criteria: {
        ...Object.fromEntries(years.map((year) => [year, year])),
        [NONE]: 'Another year, or it is not clear',
      },
    },
  })

  const likelyCounties = Object.entries(first.county.probabilities)
    .filter(([county, probability]) => probability >= MIN_COUNTY_PROBABILITY || county === first.county.choice)
    .sort(([, one], [, other]) => other - one)
    .slice(0, MAX_COUNTIES)
    .map(([county]) => county)
  const { place } = await ask(ai, model, excerpt, {
    place: {
      type: 'choice',
      instructions: 'Which municipality or county government does this document belong to?',
      criteria: { ...describePlaces(likelyCounties), [NONE]: 'None of these' },
    },
  })

  const probabilities = [place, first.kind, first.year].map((answer) => answer.probabilities[answer.choice] ?? 0)
  const kind = documentKindSchema.catch('other').parse(first.kind.choice)
  const townCode = places.some((known) => known.code === place.choice) ? place.choice : null
  const year = years.includes(first.year.choice) ? Number(first.year.choice) : null
  const isComplete = townCode !== null && year !== null && kind !== 'other'

  return {
    source: 'model',
    town_code: townCode,
    kind,
    year,
    is_sure: isComplete && Math.min(...probabilities) >= MIN_PROBABILITY,
  }
}

function describePlaces(counties: string[]): Record<string, string> {
  const nearby = (places as Place[]).filter((place) => counties.includes(place.county))
  return Object.fromEntries(
    nearby.map(({ code, name, county }) => [
      code,
      code.endsWith('00') ? `${name}'s own government` : `${name}, ${county} County`,
    ]),
  )
}
