"""HTTP front for the gateway: OpenAI-compatible POST /v1/chat/completions, GET /metrics, GET /healthz.
Teams are named by the X-Team header (in a real platform, take it from a verified token, not a header).
Streaming: when the request has "stream": true, the backend's response is copied chunk by chunk.
Status: integration tested on the build laptop against a fake backend on 127.0.0.1.

  BACKENDS=http://127.0.0.1:8081,http://127.0.0.1:8082 BUDGETS=team-a:100000,team-b:50000 \
    python3 server.py --port 8080
"""

import argparse
import json
import os
import sys
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from gateway import Gateway

TIMEOUT = 60


def urllib_send(url, body):
    req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.reason}


def parse_budgets(text):
    out = {}
    for part in filter(None, text.split(",")):
        team, n = part.split(":")
        out[team.strip()] = int(n)
    return out


def make_handler(gw):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):  # quiet; metrics carry the signal
            pass

        def _send(self, status, body, ctype="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/healthz":
                self._send(200, {"ok": True})
            elif self.path == "/metrics":
                self._send(200, gw.metrics().encode(), "text/plain; version=0.0.4")
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                self._send(404, {"error": "not found"})
                return
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            except ValueError:
                self._send(400, {"error": "body is not JSON"})
                return
            team = self.headers.get("X-Team", "")
            if body.get("stream") is True:
                self._stream(team, body)
                return
            status, resp = gw.handle(team, body)
            self._send(status, resp)

        def _stream(self, team, body):
            """Checks the same limits, then copies the backend's event stream through unchanged.
            Token usage for streams is charged from the final usage chunk when the backend sends one."""
            status, resp = gw.precheck(team, body)
            if status != 200:
                self._send(status, resp)
                return
            url = gw.router.pick()
            req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
            try:
                upstream = urllib.request.urlopen(req, timeout=TIMEOUT)
            except (urllib.error.URLError, OSError):
                gw.router.mark_failed(url)
                self._send(502, {"error": "backend unreachable"})
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            with upstream:
                for line in upstream:
                    gw.charge_stream_line(team, line)
                    self.wfile.write(f"{len(line):x}\r\n".encode() + line + b"\r\n")
                    self.wfile.flush()
            self.wfile.write(b"0\r\n\r\n")

    return Handler


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # the default of 5 drops connections under concurrent load (found by test_perf)
    daemon_threads = True


def serve(gw, host, port):
    return Server((host, port), make_handler(gw))


def make_tracer(url, service="llm-gateway", every=2.0):
    """OTLP_URL set: return (tracer, exporter) with a daemon thread flushing every `every` seconds.
    Unset: (None, None), so tracing costs nothing. The exporter lives in observability/otel/otlp.py."""
    if not url:
        return None, None
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "observability", "otel"))
    import otlp

    exp = otlp.BatchExporter(url, service)

    def loop():
        while True:
            threading.Event().wait(every)
            exp.flush()

    threading.Thread(target=loop, daemon=True).start()
    return exp.add, exp


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--bind", default="127.0.0.1")
    a = ap.parse_args()
    gw = Gateway(backends=os.environ["BACKENDS"].split(","), budgets=parse_budgets(os.environ["BUDGETS"]),
                 rate=float(os.environ.get("RATE", "20")), burst=int(os.environ.get("BURST", "40")),
                 send=urllib_send, tracer=make_tracer(os.environ.get("OTLP_URL"))[0])
    serve(gw, a.bind, a.port).serve_forever()
