"""Integration tests: the router's HTTP front with three fake backends on 127.0.0.1 that say who
served. Status: runnable on the build laptop (localhost only).

Run: python3 ai-infra/llm-d/tests/test_server.py
"""

import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import router  # noqa: E402
import server  # noqa: E402


def make_backend(name):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            data = json.dumps({"served_by": name}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    return H


def start(srv):
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class RouterHTTP(unittest.TestCase):
    def setUp(self):
        self.backends = [start(server.Server(("127.0.0.1", 0), make_backend(n))) for n in ("a", "b", "c")]
        self.urls = [f"http://127.0.0.1:{b.server_address[1]}" for b in self.backends]
        self.r = router.Router(self.urls)
        self.front = start(server.serve(self.r, "127.0.0.1", 0))
        self.base = f"http://127.0.0.1:{self.front.server_address[1]}"

    def tearDown(self):
        self.front.shutdown()
        for b in self.backends:
            b.shutdown()

    def ask(self, system, user="q"):
        body = json.dumps({"model": "m", "messages": [{"role": "system", "content": system},
                                                      {"role": "user", "content": user}]}).encode()
        req = urllib.request.Request(self.base + "/v1/chat/completions", body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())["served_by"]

    def test_same_prefix_sticks_to_one_backend(self):
        served = {self.ask("tenant-42 prompt", f"q{i}") for i in range(20)}
        self.assertEqual(len(served), 1)

    def test_many_prefixes_use_every_backend(self):
        served = {self.ask(f"tenant-{i}") for i in range(60)}
        self.assertEqual(served, {"a", "b", "c"})

    def test_dead_backend_is_skipped(self):
        home = self.ask("tenant-7")
        idx = {"a": 0, "b": 1, "c": 2}[home]
        self.backends[idx].shutdown()
        self.backends[idx].server_close()
        self.assertNotEqual(self.ask("tenant-7"), home)

    def test_metrics_count_per_backend(self):
        self.ask("tenant-1")
        with urllib.request.urlopen(self.base + "/metrics", timeout=10) as r:
            self.assertIn(b"router_requests_total", r.read())


if __name__ == "__main__":
    unittest.main()
