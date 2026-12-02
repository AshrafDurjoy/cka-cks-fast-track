"""CPU stand-in for a model server: answers POST /v1/chat/completions after DELAY_MS, GET /health.
Version comes from VERSION. Used by the kind canary drill, not a real model. Status: tested on 127.0.0.1.
"""

import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        out = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        self._send(200, {"ok": True, "version": os.environ.get("VERSION", "v1")})

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        time.sleep(int(os.environ.get("DELAY_MS", "20")) / 1000)
        self._send(200, {"version": os.environ.get("VERSION", "v1"),
                         "choices": [{"message": {"content": "ok"}}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}})


if __name__ == "__main__":
    Server((os.environ.get("BIND", "0.0.0.0"), int(os.environ.get("PORT", "8000"))), H).serve_forever()
