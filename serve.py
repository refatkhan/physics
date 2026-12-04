"""Run the web version locally (shared API handler):  python serve.py  ->  http://localhost:8000"""

from functools import partial
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from api.calc import handler as Api


class Dev(SimpleHTTPRequestHandler):
    _send = Api._send
    timeout = 25  # bound local socket reads (not symbolic calculation time)

    def do_GET(self):
        return Api.do_GET(self) if self.path.startswith("/api/") else super().do_GET()

    def do_POST(self):
        return Api.do_POST(self) if self.path.startswith("/api/") else self.send_error(404)


if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"PhysiForge web: http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), partial(Dev, directory=str(Path(__file__).resolve().parent / "public"))).serve_forever()
