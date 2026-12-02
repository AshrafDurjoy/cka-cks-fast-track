"""Performance test: 200 requests (8 threads) through the gateway to an instant fake backend on
127.0.0.1; the gateway's added p95 latency must stay under a threshold. Status: runnable on the
build laptop. The threshold is a starting guess; set it from M1 runs (docs/test-strategy.md).

Run: python3 ai-infra/llm-gateway/tests/test_perf.py
"""

import json
import os
import statistics
import sys
import time
import unittest
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gateway  # noqa: E402
import server  # noqa: E402
from test_server import FakeBackend, start  # noqa: E402

P95_OVERHEAD_MS = 50.0
N, WORKERS = 200, 8


def p95(xs):
    return statistics.quantiles(xs, n=20)[18]


def timed_post(url, team=None):
    headers = {"Content-Type": "application/json"}
    if team:
        headers["X-Team"] = team
    body = json.dumps({"model": "m", "messages": [{"role": "user", "content": "hi"}]}).encode()
    t = time.perf_counter()
    with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=10) as r:
        r.read()
    return (time.perf_counter() - t) * 1000


class Performance(unittest.TestCase):
    def test_gateway_overhead_p95(self):
        backend = start(server.Server(("127.0.0.1", 0), FakeBackend))
        burl = f"http://127.0.0.1:{backend.server_address[1]}"
        gw = gateway.Gateway(backends=[burl], budgets={"perf": 10**9}, rate=10**6, burst=10**6, send=server.urllib_send)
        srv = start(server.serve(gw, "127.0.0.1", 0))
        gurl = f"http://127.0.0.1:{srv.server_address[1]}/v1/chat/completions"
        try:
            with ThreadPoolExecutor(WORKERS) as ex:
                direct = list(ex.map(lambda _: timed_post(burl + "/v1/chat/completions"), range(N)))
                via = list(ex.map(lambda _: timed_post(gurl, "perf"), range(N)))
        finally:
            srv.shutdown()
            backend.shutdown()
        overhead = p95(via) - p95(direct)
        print(f"\np95 direct {p95(direct):.1f} ms, via gateway {p95(via):.1f} ms, overhead {overhead:.1f} ms")
        self.assertLess(overhead, P95_OVERHEAD_MS)


if __name__ == "__main__":
    unittest.main()
