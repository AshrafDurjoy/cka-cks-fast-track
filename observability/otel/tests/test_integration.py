"""Integration: gateway HTTP server + OTLP exporter + a fake collector, all on 127.0.0.1.
A chat request through the gateway must arrive at the collector as an OTLP span. Status: run on the build laptop.

Run: python3 observability/otel/tests/test_integration.py   (stdlib only)
"""

import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "ai-infra", "llm-gateway"))
import gateway as gw  # noqa: E402
import server  # noqa: E402

RECEIVED = []


class Collector(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        RECEIVED.append((self.path, self.headers["Content-Type"], json.loads(body)))
        self.send_response(200)
        self.end_headers()


class Backend(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        out = json.dumps({"choices": [], "usage": {"prompt_tokens": 1, "completion_tokens": 1}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


def start(srv):
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class EndToEndOnLocalhost(unittest.TestCase):
    def test_request_becomes_otlp_span(self):
        col = start(server.Server(("127.0.0.1", 0), Collector))
        be = start(server.Server(("127.0.0.1", 0), Backend))
        tracer, exp = server.make_tracer(f"http://127.0.0.1:{col.server_address[1]}/v1/traces", every=60)
        g = gw.Gateway([f"http://127.0.0.1:{be.server_address[1]}"], {"team-a": 1000}, 50.0, 50,
                       send=server.urllib_send, tracer=tracer)
        srv = start(server.serve(g, "127.0.0.1", 0))
        try:
            req = urllib.request.Request(
                f"http://127.0.0.1:{srv.server_address[1]}/v1/chat/completions",
                data=json.dumps({"model": "m", "messages": [{"role": "user", "content": "hi"}]}).encode(),
                headers={"Content-Type": "application/json", "X-Team": "team-a"}, method="POST")
            with urllib.request.urlopen(req, timeout=5) as r:
                self.assertEqual(r.status, 200)
            exp.flush()
            self.assertEqual(len(RECEIVED), 1)
            path, ctype, doc = RECEIVED[0]
            self.assertEqual((path, ctype), ("/v1/traces", "application/json"))
            span = doc["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
            attrs = {a["key"]: a["value"] for a in span["attributes"]}
            self.assertEqual(attrs["gateway.team"], {"stringValue": "team-a"})
            self.assertEqual(attrs["http.response.status_code"], {"intValue": "200"})
        finally:
            for s in (srv, col, be):
                s.shutdown()
                s.server_close()

    def test_no_otlp_url_no_tracer(self):
        self.assertEqual(server.make_tracer(""), (None, None))


if __name__ == "__main__":
    unittest.main()
