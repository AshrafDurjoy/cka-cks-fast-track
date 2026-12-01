"""Alertmanager webhook receiver that prints one line per alert. Plan day 19.

Usage (Status: not run):
  python3 -m tools.python.alertsink --port 9095
Binds to 127.0.0.1 only. Point an Alertmanager webhook receiver at it through a port-forward.
"""

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


def summarise(payload):
    lines = []
    for a in payload.get("alerts", []):
        labels = a.get("labels", {})
        lines.append("[{}] {} {} {}: {}".format(
            a.get("status", "unknown"),
            labels.get("severity", "none"),
            labels.get("alertname", "unnamed"),
            labels.get("namespace", "-"),
            a.get("annotations", {}).get("summary", ""),
        ))
    return lines


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except ValueError:
            self.send_response(400)
            self.end_headers()
            return
        for line in summarise(payload):
            print(line, flush=True)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


def main(argv=None):
    ap = argparse.ArgumentParser(description="Print Alertmanager webhooks")
    ap.add_argument("--port", type=int, default=9095)
    args = ap.parse_args(argv)
    HTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
