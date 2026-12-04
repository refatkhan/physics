"""HTTP API handler: GET -> formula catalogue, POST {action, ...} -> thermocalc.handle()."""

import json
import os
import sys
from functools import lru_cache
from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from thermocalc import handle  # noqa: E402

MAX_BODY = 20_000  # bytes; equations are capped at 500 chars anyway


@lru_cache(maxsize=1)
def catalogue_bytes():
    return json.dumps(handle({"action": "catalog"}), ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path != "/api/calc":
            return self._send({"ok": False, "error": "Unknown API endpoint."}, status=404)
        self._send(catalogue_bytes(), cache=True)

    def do_POST(self):
        if urlsplit(self.path).path != "/api/calc":
            return self._send({"ok": False, "error": "Unknown API endpoint."}, status=404)
        try:
            length = int(self.headers.get("content-length") or 0)
        except ValueError:
            return self._send({"ok": False, "error": "Invalid Content-Length."}, status=400)
        if length <= 0:
            return self._send({"ok": False, "error": "Request body is required."}, status=400)
        if length > MAX_BODY:
            return self._send({"ok": False, "error": "Request too large."}, status=413)
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, RecursionError):
            return self._send({"ok": False, "error": "Invalid JSON request."}, status=400)
        self._send(handle(payload))

    def _send(self, body, status=200, cache=False):
        try:
            data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
        except (ValueError, OverflowError):
            status = 422
            data = b'{"ok":false,"error":"Result exceeds supported numeric range."}' 
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "public, s-maxage=86400" if cache else "no-store")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass  # client navigated away or timed out
