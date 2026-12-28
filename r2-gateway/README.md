# R2 gateway

> 🤖 **Agent-written.** This document was written by an AI agent.

A Cloudflare Worker that gives the fetch session limited access to the project's two R2 buckets, `munibudget-staging` and `munibudget-data`.

**Why it exists.** The fetch session runs in a Claude Code cloud environment, where a key should be saved as a _network secret_ so that it never enters the container. R2's bucket-limited tokens work only with its S3-compatible API, which needs each request signed with a key inside the container. The Worker reaches the buckets through its own bindings instead, and the session needs only a bearer token for the Worker, which a network secret can carry.

## What it allows

|                   | `munibudget-staging` | `munibudget-data`           |
| ----------------- | -------------------- | --------------------------- |
| List and read     | yes                  | yes                         |
| Add an object     | no                   | yes, if its SHA-256 matches |
| Overwrite, delete | no                   | no                          |

There are two exceptions, both for the [file submission page](#the-file-submission-page): a person who signs in to it can add files to staging's `incoming/`, and labels for them to its `upload-labels/`, and the fetch session can replace one object, the list of files wanted (`file-requests/current.json` in `munibudget-data`).

These limits are in the code (`src/index.ts`), not in Cloudflare's settings: a Worker's binding to a bucket always allows everything.

New objects can only have these keys:

- `files/<sha256>.<ext>`: original files;
- `tables/<table>/<partition>/<sha256>.<ext>`: large tables;
- `derived/<path>`: OCR text and the like. The SHA-256 is given with the request. A new run with other results needs a new path, since nothing is overwritten.

Large files are joined under `incoming/`, checked, and copied to their real key. The Worker then deletes its temporary copy, the only thing it ever deletes.

**Public files.** Anyone can read the files that the site is built from, the objects under `tables/site_files/`, without a token. They are the towns' and counties' files, which this repository has made public anyway. Nobody can list them this way: the index in the repository gives their hashes.

## Requests

Every request but the public one needs `Authorization: Bearer <token>`. Keys go in the query string, percent-encoded.

| Request                                             | Does                                                        |
| --------------------------------------------------- | ----------------------------------------------------------- |
| `GET /{staging,data}/list?prefix=&cursor=&limit=`   | Lists up to 1,000 objects; `cursor` is null at the end      |
| `GET /{staging,data}/object?key=`                   | Reads an object; `Range: bytes=N-` resumes a download       |
| `PUT /data/object?key=&sha256=`                     | Adds an object of up to 100 MB (Cloudflare's body limit)    |
| `POST /data/upload?key=&sha256=`                    | Starts a large upload; returns `uploadId`                   |
| `PUT /data/upload?key=&sha256=&uploadId=&part=`     | Adds a part: equal sizes of at least 5 MiB, except the last |
| `POST /data/upload/complete?key=&sha256=&uploadId=` | Joins and checks the parts, given as `[{partNumber, etag}]` |
| `GET /public/site-files/<name>/<sha256>.json.gz`    | Reads one of the site's files, gzipped, without a token     |

| `GET /submissions` | Reads the list of files wanted, and every upload |
| `PUT /submissions/requests` | Replaces the list, if it is valid |
| `POST /submissions/identify` | Guesses what a document is, to measure the guesses. Stores nothing |

`sha256` is optional where the key contains it. Adding an object that is already there answers `"status": "exists"`; other contents under the same key answer 409, and a wrong hash 422.

`scripts/r2.py` is the client:

```bash
python3 -I scripts/r2.py check
```

## The file submission page

`https://munibudget-data.alanjay1.workers.dev/submit/` asks a person for the files that the fetch session cannot download, one at a time, most wanted first. It opens the closest known page in a new tab, takes the file by drag and drop, and moves on to the next request. A second zone takes any other files and does not move on. Several files dropped together count as other files wherever they are dropped, so each is matched to the list by what it is.

- **The list** is `data/manual/file_requests.json` in this repository. `scripts/file_requests.py publish` shows it on the page at once, without a deployment.
- **An upload** is stored in `munibudget-staging` at `incoming/<request ID, or "any">/<upload ID>/<file name>`. Its metadata says which request it answers, which request was on screen, the original file name and the request's link. Nothing overwrites or deletes an upload. A file can be up to 100 MB, Cloudflare's limit.
- **What each file is** is guessed after it is stored, so that a pile of files can be dropped at once. The browser reads the text of a PDF file's first pages, or draws the first two if they are scans, and a [decision model](https://developers.cloudflare.com/workers-ai/concepts/decision-models/) on Workers AI picks the town or county, the kind of document and the year (`src/identify.ts`). A file whose guess is at least 80% likely in every part, and fits a request, answers that request. Otherwise the page asks the person, who can also change any answer. A file's name in the list opens a preview, with the same question beside it, which goes on to the next file after an answer. Only PDF files can be shown there; others can be downloaded. In the list, nothing can be answered until every file has been sent and looked at, so that it does not move while the person is choosing. In the preview, a file can be answered as soon as it has been looked at itself.
- **A guess never moves or renames a file.** It is a label, stored at `upload-labels/<upload ID>/<label ID>`. A person's label counts over the model's.
- **If the model cannot be asked,** for example because the account's free daily allowance is used up, the file is still stored, and the person is asked instead.
- **"It is not there"** stores a report in the same place, with an optional note.
- **A request is waiting** once it has an upload that the list's `handled_uploads` does not name, and leaves the page once its `status` is not `wanted`.
- **The fetch session** reads what was sent with `scripts/file_requests.py list` and `fetch`.

The page's script is written in TypeScript, in `page/`, and the rest of the page is in `public/submit/`. Whenever the Worker is run or deployed, `scripts/build-page.mjs` builds the script into `public/submit/app.js`, and copies pdf.js, which reads PDF files, from `node_modules`. Neither is in git. The page shows nothing until its reader signs in with the secret `SUBMIT_PASSWORD`. Its API is in `src/submissions.ts`. The password gives no access to anything else here, and the session's token gives no access to the page.

## Deploying

Cloudflare deploys the Worker whenever a change to this folder is merged to `main`. Other branches are never built: this code is all that limits what the fetch session can do to the buckets, so only reviewed code runs.

### Setting it up, once

1. **Protect `main` on GitHub,** so that a change reaches it only through a pull request. In the repository's **Settings** → **Rules** → **Rulesets**, create a branch ruleset that is **Active**, targets the default branch, and has **Require a pull request before merging** on, with 0 approvals required. Without it, anything that can push to `main` can deploy.
2. **Connect the repository in Cloudflare:** **Workers & Pages** → **Create** → **Import a repository**, and choose this one. If it is not listed, give Cloudflare's GitHub app access to it, on GitHub under **Settings** → **Applications**.

   | Setting                        | Value                                             |
   | ------------------------------ | ------------------------------------------------- |
   | Project name                   | `munibudget-data`, exactly as in `wrangler.jsonc` |
   | Production branch              | `main`                                            |
   | Path (under Advanced settings) | `r2-gateway`                                      |
   | Build command                  | none                                              |
   | Deploy command                 | `npx wrangler deploy`                             |
   | Enable Preview builds          | **off**                                           |

   Then deploy. Its address is `https://munibudget-data.alanjay1.workers.dev`.

3. **Build only for this folder:** in the Worker's **Settings** → **Build** → **Build watch paths**, set the include path to `r2-gateway/*`. Check under **Branch control** that preview builds are off.
4. **Give the Worker its token.** Make a random one, of letters and digits and at least 32 characters, with a password manager or `openssl rand -hex 32`. In the Worker's **Settings** → **Variables and Secrets**, add it as a **Secret** named `ACCESS_TOKEN`. Until then the Worker refuses every request but those for public files. Later deployments keep it.
5. **Give the fetch session the same token,** in its cloud environment, as a **network secret**: type Bearer, host `munibudget-data.alanjay1.workers.dev`. Do not paste it into a chat.
6. **Add the address** to the same environment, as an ordinary environment variable `R2_GATEWAY_URL`.

7. **Set the page's password.** Make a random one of at least 20 characters with a password manager, and add it beside the token as a **Secret** named `SUBMIT_PASSWORD`. Until then the page cannot be used. Changing it signs everyone out.

To replace the token, repeat steps 4 and 5.

## Developing

The model has no local version. The tests use a stand-in, and `wrangler dev` needs a Cloudflare sign-in for the real one.

`npm test` runs the tests against a local imitation of R2, and `npm run typecheck` checks the types. To try the client against a local Worker, run `npx wrangler dev --var ACCESS_TOKEN:<any 32 or more characters> --var SUBMIT_PASSWORD:<any 20 or more>` and set `R2_GATEWAY_URL=http://localhost:8787` and `R2_GATEWAY_LOCAL_TOKEN` to the same characters.
