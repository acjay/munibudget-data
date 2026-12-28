/** The form that asks a person what a file is, starting from the best guess. */

import { documentKindSchema, type ShownRequest, type Upload } from '../src/schemas'
import type { PersonLabel } from './api'
import { make } from './elements'
import { KIND_NAMES, namePlace } from './names'
import { saveLabel } from './sending'
import { findPlace, findRequest } from './state'

/** The kind that the form starts from when there is no guess, because most files are budgets. */
const USUAL_KIND = 'adopted_budget'

/**
 * Makes the form for an upload.
 *
 * `isDoubtful` says that the model thinks the file is not what it was sent as. The form then says what it was sent as,
 * and has a button to keep it that way. `handleSaved` is told whether the person's answer could be stored.
 */
export function drawLabelForm(
  upload: Upload,
  isDoubtful: boolean,
  handleSaved: (isSaved: boolean) => void = () => {},
): HTMLFormElement {
  const save = (label: PersonLabel): Promise<void> => saveLabel(upload, label).then(handleSaved)

  const request = findRequest(upload.request_id)
  const place = drawPlaceField(upload.label?.town_code ?? request?.town_code)
  const year = drawYearField(upload.label?.year)
  const kind = drawKindField(upload)
  const form = make('form', {}, [
    place,
    year,
    kind,
    make('button', { className: 'primary', textContent: 'That is right' }),
  ])

  if (isDoubtful && request) {
    form.prepend(make('span', { textContent: `Sent for ${request.town}, ${request.document}. Is it this?` }))
    form.append(...drawKeepButton(request, save))
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault()
    const chosenPlace = findPlace((candidate) => namePlace(candidate) === place.value.trim())
    if (!chosenPlace) {
      place.setCustomValidity('Choose a town or county from the list')
      place.reportValidity()

      return
    }

    save({
      town_code: chosenPlace.code,
      kind: documentKindSchema.parse(kind.value),
      year: Number(year.value),
    })
  })

  return form
}

/** A field for the town or county, which suggests names from the page's list of places. */
function drawPlaceField(guessedCode: string | undefined): HTMLInputElement {
  const guess = findPlace((candidate) => candidate.code === guessedCode)
  const field = make('input', {
    type: 'text',
    required: true,
    placeholder: 'Town or county',
    ariaLabel: 'Town or county',
    value: guess ? namePlace(guess) : '',
  })
  field.setAttribute('list', 'places')

  // The form's complaint about an unknown name would otherwise stay after the name is corrected.
  field.addEventListener('input', () => field.setCustomValidity(''))

  return field
}

function drawYearField(guess: number | null | undefined): HTMLInputElement {
  return make('input', {
    type: 'number',
    required: true,
    min: '1990',
    max: '2100',
    placeholder: 'Year',
    ariaLabel: 'Year',
    value: String(guess ?? ''),
  })
}

function drawKindField({ label }: Upload): HTMLSelectElement {
  const options = Object.entries(KIND_NAMES).map(([value, textContent]) => make('option', { value, textContent }))
  const field = make('select', { ariaLabel: 'Kind of document' }, options)
  field.value = label?.kind ?? USUAL_KIND

  return field
}

/** The button to keep a file as what it was sent for. None if the request does not say which kind of document it wants. */
function drawKeepButton({ town_code, wanted }: ShownRequest, save: (label: PersonLabel) => void): HTMLButtonElement[] {
  if (!wanted) return []

  const button = make('button', { type: 'button', textContent: 'No, it is what I sent it for' })
  button.addEventListener('click', () => save({ town_code, kind: wanted.kinds[0] ?? 'other', year: wanted.year }))

  return [button]
}
