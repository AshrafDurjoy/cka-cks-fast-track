"""Integration tests: the real HTTP gateway in front of a fake OpenAI-compatible backend, both on
127.0.0.1 in this process. Status: runnable on the build laptop (localhost only, no installs).

Run: python3 ai-infra/llm-gateway/tests/test_server.py
"""

import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gateway  # noqa: E402
import server  # noqa: E402


class FakeBackend(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    calls = 0

    def log_message(self, *a):
        pass

    def do_POST(self):
        FakeBackend.calls += 1
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if body.get("stream"):
            lines = [b'data: {"choices":[{"delta":{"content":"he"}}]}\n\n',
                     b'data: {"choices":[{"delta":{"content":"llo"}}],"usage":{"prompt_tokens":3,"completion_tokens":2}}\n\n',
                     b"data: [DONE]\n\n"]
            data = b"".join(lines)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        data = json.dumps({"choices": [{"message": {"content": "hello"}}],
                           "usage": {"prompt_tokens": 3, "completion_tokens": 2}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def start(srv):
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


class GatewayHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend = start(server.Server(("127.0.0.1", 0), FakeBackend))
        burl = f"http://127.0.0.1:{cls.backend.server_address[1]}"
        dead = "http://127.0.0.1:9"  # nothing listens: tests fallback
        cls.gw = gateway.Gateway(backends=[dead, burl], budgets={"team-a": 1000, "team-b": 4},
                                 rate=100, burst=100, send=server.urllib_send)
        cls.srv = start(server.serve(cls.gw, "127.0.0.1", 0))
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.backend.shutdown()

    def post(self, team, body):
        req = urllib.request.Request(self.base + "/v1/chat/completions", json.dumps(body).encode(),
                                     {"Content-Type": "application/json", "X-Team": team})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def test_chat_goes_through_and_falls_back_past_dead_backend(self):
        status, raw = self.post("team-a", {"model": "m", "messages": [{"role": "user", "content": "hi"}]})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["choices"][0]["message"]["content"], "hello")

    def test_budget_enforced_over_http(self):
        msg = {"model": "m", "messages": [{"role": "user", "content": "hi"}]}
        self.assertEqual(self.post("team-b", msg)[0], 200)   # uses 5 of 4 tokens
        self.assertEqual(self.post("team-b", msg)[0], 402)

    def test_streaming_passthrough_and_usage_charged(self):
        before = self.gw.budgets.used["team-a"]
        status, raw = self.post("team-a", {"model": "m", "stream": True, "messages": [{"role": "user", "content": "hi"}]})
        self.assertEqual(status, 200)
        self.assertIn(b"[DONE]", raw)
        self.assertEqual(self.gw.budgets.used["team-a"], before + 5)

    def test_unknown_team_and_bad_json(self):
        self.assertEqual(self.post("", {"model": "m", "messages": []})[0], 403)
        req = urllib.request.Request(self.base + "/v1/chat/completions", b"not json", {"X-Team": "team-a"})
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(req, timeout=10)
        self.assertEqual(cm.exception.code, 400)

    def test_metrics_and_health(self):
        with urllib.request.urlopen(self.base + "/healthz", timeout=10) as r:
            self.assertEqual(r.status, 200)
        with urllib.request.urlopen(self.base + "/metrics", timeout=10) as r:
            self.assertIn(b"gateway_requests_total", r.read())


if __name__ == "__main__":
    unittest.main()
