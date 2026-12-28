/** Which of the files sent only a person can say what they are. */

import type { Upload } from '../src/schemas'
import { sentFiles, uploadsBeingCorrected, uploadsBeingIdentified } from './state'

/** The files that have a question for the person, the newest first. */
export function listQuestions(): Upload[] {
  return sentFiles().filter(needsPerson)
}

/** Whether only a person can say what a file is, or a person has asked to change it. */
export function needsPerson(upload: Upload): boolean {
  if (uploadsBeingIdentified.has(upload.id)) return false

  if (uploadsBeingCorrected.has(upload.id) || isDoubtful(upload)) return true

  return !upload.request_id && !upload.label?.is_sure
}

/** Whether the model is sure that a file is not what it was sent as. */
export function isDoubtful({ request_id, label, is_as_requested }: Upload): boolean {
  return Boolean(request_id && label?.source === 'model' && label.is_sure && !is_as_requested)
}
