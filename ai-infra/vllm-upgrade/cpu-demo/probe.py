"""Canary probe used as an Argo Rollouts Job analysis: send N requests to the canary Service, compute p95,
exit 1 if p95 exceeds MAX_P95_MS or any request fails. Status: tested on 127.0.0.1.

  URL=http://vllm-demo-canary:8000 N=40 MAX_P95_MS=300 python3 probe.py
"""

import json
import os
import sys
import time
import urllib.request


def p95(values):
    s = sorted(values)
    return s[max(0, int(round(0.95 * len(s))) - 1)]


def run(url, n, max_p95_ms):
    lat, errors = [], 0
    body = json.dumps({"model": "demo", "messages": [{"role": "user", "content": "hi"}]}).encode()
    for _ in range(n):
        t = time.perf_counter()
        try:
            req = urllib.request.Request(url + "/v1/chat/completions", data=body,
                                         headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=5) as r:
                r.read()
        except OSError:
            errors += 1
        lat.append((time.perf_counter() - t) * 1000)
    result = {"p95_ms": round(p95(lat), 1), "errors": errors, "requests": n}
    return result, (errors == 0 and result["p95_ms"] <= max_p95_ms)


if __name__ == "__main__":
    res, ok = run(os.environ["URL"], int(os.environ.get("N", "40")), float(os.environ.get("MAX_P95_MS", "300")))
    print(json.dumps(res))
    sys.exit(0 if ok else 1)
