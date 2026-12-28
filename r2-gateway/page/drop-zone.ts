/** Zones that files are dropped on. */

import { showMessage } from './elements'

const HOVER_CLASS = 'is-over'

/**
 * Lets files be dropped on a zone, or chosen with its button.
 *
 * The zone must hold a file input, and can hold a button with the class `choose` that opens it.
 */
export function acceptFiles(zone: HTMLElement, handleFiles: (files: File[]) => void): void {
  const input = zone.querySelector<HTMLInputElement>('input[type="file"]')
  if (!input) throw new Error('A drop zone has no file input')

  zone.querySelector('.choose')?.addEventListener('click', () => input.click())
  input.addEventListener('change', () => {
    handleFiles([...(input.files ?? [])])

    // Choosing the same file again would otherwise not count as a change.
    input.value = ''
  })

  zone.addEventListener('dragover', () => zone.classList.add(HOVER_CLASS))
  zone.addEventListener('dragleave', (event) => {
    // Moving over something inside the zone is not leaving it.
    const isStillInside = event.relatedTarget instanceof Node && zone.contains(event.relatedTarget)
    if (!isStillInside) zone.classList.remove(HOVER_CLASS)
  })
  zone.addEventListener('drop', (event) => {
    zone.classList.remove(HOVER_CLASS)
    const files = [...(event.dataTransfer?.files ?? [])]
    if (files.length) handleFiles(files)
    else showMessage('That was not a file. Drag the file itself, from your downloads folder.', true)
  })
}
