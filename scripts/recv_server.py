#!/usr/bin/env python3
"""Tiny local receiver: lets the built-in browser (which can reach sites that block curl)
POST downloaded bytes to disk. Usage: recv_server.py <dest_dir> <seconds>"""
import sys, os, time, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
dest = sys.argv[1]; secs = int(sys.argv[2]); os.makedirs(dest, exist_ok=True)
class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_GET(self):
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b'pong')
    def do_POST(self):
        q = parse_qs(urlparse(self.path).query); name = os.path.basename(q.get('name', ['x.bin'])[0])
        n = int(self.headers.get('Content-Length', 0)); data = self.rfile.read(n)
        with open(os.path.join(dest, name), 'wb') as f: f.write(data)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(str(len(data)).encode())
    def log_message(self, *a): pass
srv = HTTPServer(('127.0.0.1', 8765), H)
threading.Timer(secs, srv.shutdown).start()
srv.serve_forever()
