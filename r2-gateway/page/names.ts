/** How the page names kinds of document and places. */

import type { Place } from '../src/labels'
import type { DocumentKind } from '../src/schemas'

export const KIND_NAMES: Record<DocumentKind, string> = {
  adopted_budget: 'adopted budget',
  introduced_budget: 'introduced budget',
  user_friendly_budget: 'user-friendly budget',
  debt_statement: 'annual debt statement',
  financial_statement: 'annual financial statement',
  audit: 'audit',
  other: 'other document',
}

/** How a county's code ends. A municipality's ends in its number within the county. */
const COUNTY_CODE_ENDING = '00'

/** A place as the person picks it from a list. The county tells towns with the same name apart. */
export function namePlace({ code, name, county }: Place): string {
  return code.endsWith(COUNTY_CODE_ENDING) ? name : `${name}, ${county} County`
}
