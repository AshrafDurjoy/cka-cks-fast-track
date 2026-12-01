"""Fake DCGM exporter: serves DCGM_FI_DEV_GPU_UTIL with a namespace label so the
gpu/cost rules can be practised on the M1 without a GPU. Status: not run.

Usage: python3 gpu/fake/exporter.py --spec "team-a:80,team-b:2" --port 9400
Bind is 127.0.0.1 by default; in a pod pass --bind 0.0.0.0.
"""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer

METRIC = "DCGM_FI_DEV_GPU_UTIL"


def parse(spec):
    out = []
    for i, part in enumerate(p for p in spec.split(",") if p):
        ns, util = part.split(":")
        util = int(util)
        if not 0 <= util <= 100:
            raise ValueError(f"utilisation {util} outside 0-100")
        out.append((ns, i, util))
    return out


def render(gpus):
    lines = [f"# HELP {METRIC} GPU utilisation (fake).", f"# TYPE {METRIC} gauge"]
    for ns, gpu, util in gpus:
        lines.append(f'{METRIC}{{gpu="{gpu}",namespace="{ns}"}} {util}')
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="team-a:80,team-b:2")
    ap.add_argument("--port", type=int, default=9400)
    ap.add_argument("--bind", default="127.0.0.1")
    args = ap.parse_args()
    body = render(parse(args.spec)).encode()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200 if self.path == "/metrics" else 404)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.end_headers()
            if self.path == "/metrics":
                self.wfile.write(body)

    HTTPServer((args.bind, args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
