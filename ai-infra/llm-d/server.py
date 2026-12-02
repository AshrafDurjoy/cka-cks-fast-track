"""HTTP front for the cache-affinity router: POST /v1/chat/completions goes to the backend the router
picks; a failed backend is marked down and the next one is tried. GET /metrics shows per-backend counts.
A teaching stand-in for an Endpoint Picker (EPP) behind a Gateway API InferencePool. Status: integration
tested on the build laptop against fake backends on 127.0.0.1.

  BACKENDS=http://pool-a:8080,http://pool-b:8080 python3 server.py --port 8080
"""

import argparse
import json
import os
import threading
import urllib.error
import urllib.request
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from router import NoBackend, Router

TIMEOUT = 60


class Server(ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True


def forward(url, raw):
    req = urllib.request.Request(url + "/v1/chat/completions", raw, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.status, r.read()


def make_handler(router, served, lock):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _send(self, code, data, ctype="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/metrics":
                with lock:
                    lines = [f'router_requests_total{{backend="{b}"}} {n}' for b, n in sorted(served.items())]
                self._send(200, ("\n".join(lines) + "\n").encode(), "text/plain")
            elif self.path == "/healthz":
                self._send(200, b'{"ok":true}')
            else:
                self._send(404, b'{"error":"not found"}')

        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            try:
                body = json.loads(raw or b"{}")
            except ValueError:
                self._send(400, b'{"error":"body is not JSON"}')
                return
            for _ in range(len(router.backends)):
                try:
                    url = router.pick(body)
                except NoBackend:
                    break
                with lock:
                    router.in_flight[url] += 1
                try:
                    code, data = forward(url, raw)
                except (urllib.error.URLError, OSError):
                    router.mark_down(url)  # a health checker would mark it up again
                    continue
                finally:
                    with lock:
                        router.in_flight[url] -= 1
                with lock:
                    served[url] += 1
                self._send(code, data)
                return
            self._send(502, b'{"error":"no backend available"}')

    return Handler


def serve(router, host, port):
    return Server((host, port), make_handler(router, Counter(), threading.Lock()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--bind", default="127.0.0.1")
    a = ap.parse_args()
    serve(Router(os.environ["BACKENDS"].split(","), max_in_flight=8), a.bind, a.port).serve_forever()
