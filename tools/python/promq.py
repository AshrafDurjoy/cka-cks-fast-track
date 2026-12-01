"""Small Prometheus HTTP API client. Plan day 5.

Usage (Status: not run):
  kubectl --context kind-cka -n monitoring port-forward svc/prometheus-operated 9090
  python3 -m tools.python.promq --base http://127.0.0.1:9090 --query 'up == 0'
  python3 -m tools.python.promq --base http://127.0.0.1:9090 --alerts
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request


def query_url(base, expr):
    return f"{base.rstrip('/')}/api/v1/query?{urllib.parse.urlencode({'query': expr})}"


def parse_vector(resp):
    if resp.get("status") != "success":
        raise RuntimeError(resp.get("error", "query failed"))
    return [(r["metric"], float(r["value"][1])) for r in resp["data"]["result"]]


def firing_alerts(resp):
    return [a["labels"].get("alertname", "") for a in resp["data"]["alerts"] if a.get("state") == "firing"]


def _get(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.load(r)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Query Prometheus")
    ap.add_argument("--base", default="http://127.0.0.1:9090")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--query")
    g.add_argument("--alerts", action="store_true")
    args = ap.parse_args(argv)
    if args.alerts:
        for name in firing_alerts(_get(f"{args.base.rstrip('/')}/api/v1/alerts")):
            print(name)
        return 0
    for metric, value in parse_vector(_get(query_url(args.base, args.query))):
        print(f"{json.dumps(metric, sort_keys=True)}\t{value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
