/** What every part of the Worker uses to answer requests. */

/** An error to answer with: `status` is the HTTP status, and the message is shown to the caller. */
export class HttpError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message)
  }
}

export function json(value: unknown, status = 200, headers: Record<string, string> = {}): Response {
  return Response.json(value, { status, headers: { 'cache-control': 'no-store', ...headers } })
}

/** Whether two secrets are the same, compared in a time that does not depend on where they differ. */
export async function isSameSecret(given: string, expected: string): Promise<boolean> {
  // Comparing digests gives equal lengths, which timingSafeEqual requires.
  const [givenDigest, expectedDigest] = await Promise.all([digest(given), digest(expected)])
  return crypto.subtle.timingSafeEqual(givenDigest, expectedDigest)
}

function digest(text: string): Promise<ArrayBuffer> {
  return crypto.subtle.digest('SHA-256', new TextEncoder().encode(text))
}
