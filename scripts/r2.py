"""Client for the R2 gateway (r2-gateway/README.md). Standard library only.

  python3 -I scripts/r2.py check
  python3 -I scripts/r2.py list staging 2026-12/raw/
  python3 -I scripts/r2.py get staging <key> <local file>
  python3 -I scripts/r2.py put <local file> <key>

R2_GATEWAY_URL holds the gateway's address. The agent proxy adds the access
token, so there is no token here to set.
"""

import hashlib, http.client, json, mimetypes, os, sys, time
import urllib.error, urllib.parse, urllib.request

PART = 64 * 1024 * 1024  # under Cloudflare's 100 MB request limit
CHUNK = 1024 * 1024
RETRY_STATUS = {429, 500, 502, 503, 504}


class GatewayError(Exception):
    def __init__(self, status, message):
        super().__init__(f'HTTP {status}: {message}')
        self.status = status


class _Slice:
    """Part of a file, read as a stream so a large part never sits in memory."""

    def __init__(self, path, offset, size):
        self.f = open(path, 'rb')
        self.f.seek(offset)
        self.left = size

    def read(self, n=-1):
        data = self.f.read(self.left if n < 0 else min(n, self.left))
        self.left -= len(data)
        return data


def _open(method, path, params, body=None, headers=None):
    base = os.environ['R2_GATEWAY_URL'].rstrip('/')
    req = urllib.request.Request(f'{base}{path}?{urllib.parse.urlencode(params)}', data=body, method=method)
    req.add_header('User-Agent', 'munibudget-data')
    # For tests against a local gateway only; in the cloud the proxy adds the real one.
    if os.environ.get('R2_GATEWAY_LOCAL_TOKEN'):
        req.add_header('Authorization', 'Bearer ' + os.environ['R2_GATEWAY_LOCAL_TOKEN'])
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        return urllib.request.urlopen(req, timeout=300)
    except urllib.error.HTTPError as e:
        raise GatewayError(e.code, e.read(500).decode('utf-8', 'replace')) from None


def _retry(action, tries=5):
    """Every gateway request is safe to repeat: nothing is ever overwritten."""
    for i in range(tries):
        try:
            return action()
        except (GatewayError, OSError, http.client.HTTPException) as e:
            if i == tries - 1 or (isinstance(e, GatewayError) and e.status not in RETRY_STATUS):
                raise
            time.sleep(2 ** (i + 1))


def _json(method, path, params, make_body=lambda: None, headers=None):
    def once():
        with _open(method, path, params, make_body(), headers) as r:
            return json.load(r)

    return _retry(once)


def sha256_of(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def list_objects(bucket, prefix=''):
    """Yield {key, size, uploaded, sha256}; bucket is 'staging' or 'data'."""
    cursor = None
    while True:
        params = {'prefix': prefix, **({'cursor': cursor} if cursor else {})}
        page = _json('GET', f'/{bucket}/list', params)
        yield from page['objects']
        cursor = page['cursor']
        if not cursor:
            return


def get(bucket, key, dest):
    """Download to dest, resuming if the connection drops. Returns the SHA-256."""
    tmp = dest + '.part'
    open(tmp, 'wb').close()

    def once():
        have = os.path.getsize(tmp)
        with _open('GET', f'/{bucket}/object', {'key': key}, headers={'Range': f'bytes={have}-'} if have else {}) as r:
            total = have + int(r.headers['Content-Length'])
            with open(tmp, 'ab') as f:
                while chunk := r.read(CHUNK):
                    f.write(chunk)
        if os.path.getsize(tmp) != total:
            raise OSError(f'{key}: connection closed early')

    _retry(once)
    os.replace(tmp, dest)
    return sha256_of(dest)


def put(path, key, content_type=None):
    """Add a file to munibudget-data. Returns 'stored' or 'exists'."""
    size = os.path.getsize(path)
    params = {'key': key, 'sha256': sha256_of(path)}
    headers = {'Content-Type': content_type or mimetypes.guess_type(path)[0] or 'application/octet-stream'}

    def part_headers(n):
        return {**headers, 'Content-Length': str(n)}

    if size <= PART:
        return _json('PUT', '/data/object', params, lambda: _Slice(path, 0, size), part_headers(size))['status']

    def upload():
        started = _json('POST', '/data/upload', params, lambda: b'', headers)
        if started['status'] == 'exists':
            return 'exists'
        at = {**params, 'uploadId': started['uploadId']}
        parts = []
        for n, offset in enumerate(range(0, size, PART), 1):
            length = min(PART, size - offset)
            parts.append(
                _json(
                    'PUT', '/data/upload', {**at, 'part': n}, lambda: _Slice(path, offset, length), part_headers(length)
                )
            )
        # Not repeated on its own: once joined, the upload id is spent.
        with _open(
            'POST', '/data/upload/complete', at, json.dumps(parts).encode(), {'Content-Type': 'application/json'}
        ) as r:
            return json.load(r)['status']

    return _retry(upload, tries=3)


def check():
    """List and read staging, then write to and read back from the data bucket."""
    import tempfile

    first = next(list_objects('staging'), None)
    if first is None:
        raise SystemExit('staging is empty')
    with tempfile.TemporaryDirectory() as d:
        small = next((o for o in list_objects('staging') if o['size'] < 10 * CHUNK), first)
        get('staging', small['key'], f'{d}/a')
        assert os.path.getsize(f'{d}/a') == small['size'], 'staging object has the wrong size'
        print('staging: list and read OK')
        with open(f'{d}/b', 'w') as f:
            f.write('munibudget R2 gateway access check\n')
        key = 'derived/access-check/hello.txt'
        status = put(f'{d}/b', key)
        assert get('data', key, f'{d}/c') == sha256_of(f'{d}/b'), 'read back something else'
        print(f'data: write ({status}) and read back OK')


def main(args):
    match args:
        case ['check']:
            check()
        case ['list', ('staging' | 'data') as bucket, *prefix] if len(prefix) < 2:
            for o in list_objects(bucket, *prefix):
                print(o['size'], o['sha256'] or '-', o['key'], sep='\t')
        case ['get', ('staging' | 'data') as bucket, key, dest]:
            print(get(bucket, key, dest))
        case ['put', path, key]:
            print(put(path, key))
        case _:
            sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
