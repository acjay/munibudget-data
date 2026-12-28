/** Helpers for finding and making the page's elements. */

/** The element with this ID, which index.html must have. Throws an error if it does not. */
export function byId(id: string): HTMLElement {
  const element = document.getElementById(id)
  if (!element) throw new Error(`No #${id} in the page`)

  return element
}

/** Makes an element. Text is always added as text, never as HTML, because some of it comes from outside. */
export function make<Tag extends keyof HTMLElementTagNameMap>(
  tag: Tag,
  properties: Partial<HTMLElementTagNameMap[Tag]> = {},
  children: (Node | string)[] = [],
): HTMLElementTagNameMap[Tag] {
  const element = Object.assign(document.createElement(tag), properties)
  element.append(...children)

  return element
}

/** Shows a message above the request, in place of the one before it. */
export function showMessage(text: string, isError = false): void {
  const message = byId('message')
  message.textContent = text
  message.classList.toggle('error', isError)
}

/** The text of anything that was thrown. */
export function describeError(error: unknown): string {
  return error instanceof Error ? error.message : String(error)
}
