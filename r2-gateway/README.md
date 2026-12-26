# R2 gateway

> 🤖 **Agent-written.** This document was written by an AI agent.

A Cloudflare Worker that gives the fetch session limited access to the project's two R2 buckets, `munibudget-staging` and `munibudget-data`.

**Why it exists.** The fetch session runs in a Claude Code cloud environment, where a key should be saved as a _network secret_ so that it never enters the container. R2's bucket-limited tokens work only with its S3-compatible API, which needs each request signed with a key inside the container. The Worker reaches the buckets through its own bindings instead, and the session needs only a bearer token for the Worker, which a network secret can carry.

## What it allows

|                    | `munibudget-staging` | `munibudget-data`                 |
| ------------------ | -------------------- | --------------------------------- |
| List and read      | yes                  | yes                               |
| Add an object      | no                   | yes, if its SHA-256 matches       |
| Overwrite, delete  | no                   | no                                |

These limits are in the code (`src/index.ts`), not in Cloudflare's settings: a Worker's binding to a bucket always allows everything.

New objects can only have these keys:

- `files/<sha256>.<ext>`: original files;
- `tables/<table>/<partition>/<sha256>.<ext>`: large tables;
- `derived/<path>`: OCR text and the like. The SHA-256 is given with the request. A new run with other results needs a new path, since nothing is overwritten.

Large files are joined under `incoming/`, checked, and copied to their real key. The Worker then deletes its temporary copy, the only thing it ever deletes.

## Requests

Every request needs `Authorization: Bearer <token>`. Keys go in the query string, percent-encoded.

| Request                                                    | Does                                                     |
| ---------------------------------------------------------- | -------------------------------------------------------- |
| `GET /{staging,data}/list?prefix=&cursor=&limit=`          | Lists up to 1,000 objects; `cursor` is null at the end   |
| `GET /{staging,data}/object?key=`                          | Reads an object; `Range: bytes=N-` resumes a download    |
| `PUT /data/object?key=&sha256=`                            | Adds an object of up to 100 MB (Cloudflare's body limit) |
| `POST /data/upload?key=&sha256=`                           | Starts a large upload; returns `uploadId`                |
| `PUT /data/upload?key=&sha256=&uploadId=&part=`            | Adds a part: equal sizes of at least 5 MiB, except the last |
| `POST /data/upload/complete?key=&sha256=&uploadId=`        | Joins and checks the parts, given as `[{partNumber, etag}]` |

`sha256` is optional where the key contains it. Adding an object that is already there answers `"status": "exists"`; other contents under the same key answer 409, and a wrong hash 422.

`scripts/r2.py` is the client:

```bash
python3 -I scripts/r2.py check
```

## Deploying

On a computer with Node.js 22 or later and a checkout of this repository:

1. In `r2-gateway/`, install and deploy. The first command that needs Cloudflare opens a browser to sign in. The last one prints the Worker's address, `https://munibudget-r2-gateway.<your subdomain>.workers.dev`.

   ```bash
   npm ci
   ```

   ```bash
   npx wrangler deploy
   ```

2. Make a random token, and give it to the Worker when the second command asks. Until this is done the Worker refuses every request.

   ```bash
   openssl rand -hex 32
   ```

   ```bash
   npx wrangler secret put ACCESS_TOKEN
   ```

3. In the fetch session's cloud environment, add a **network secret**: type Bearer, host `munibudget-r2-gateway.<your subdomain>.workers.dev`, and the same token as the value. Don't paste the token into a chat.

4. In the same environment, add an ordinary **environment variable** `R2_GATEWAY_URL` with the Worker's address.

To replace the token, repeat steps 2 and 3. To change the Worker, merge the change and run `npx wrangler deploy` again.

## Developing

`npm test` runs the tests against a local imitation of R2, and `npm run typecheck` checks the types. To try the client against a local Worker, run `npx wrangler dev --var ACCESS_TOKEN:<any 32 or more characters>` and set `R2_GATEWAY_URL=http://localhost:8787` and `R2_GATEWAY_LOCAL_TOKEN` to the same characters.
