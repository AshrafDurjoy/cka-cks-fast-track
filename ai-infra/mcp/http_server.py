"""MCP over HTTP: POST /mcp with a JSON-RPC body and a Bearer token. Status: tested on 127.0.0.1.
Tokens map to claims through a static table (a JSON file) for the course; production verifies a JWT
signature against the issuer's keys and then passes the same claims in. Binds 127.0.0.1 by default.

  MCP_TOKENS_FILE=tokens.json python3 http_server.py --fake      # fake cluster
  MCP_TOKENS_FILE=tokens.json python3 http_server.py --context kind-cka
"""

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import mcp_server

MAX_BODY = 64 * 1024


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128


def make_handler(srv, tokens):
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

        def do_POST(self):
            if self.path != "/mcp":
                return self._send(404, {"error": "not found"})
            auth = self.headers.get("Authorization", "")
            claims = tokens.get(auth[7:]) if auth.startswith("Bearer ") else None
            if not claims:
                return self._send(401, {"error": "missing or unknown bearer token"})
            n = int(self.headers.get("Content-Length", 0))
            if n > MAX_BODY:
                return self._send(413, {"error": "body too large"})
            try:
                req = json.loads(self.rfile.read(n))
            except ValueError:
                return self._send(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}})
            self._send(200, srv.handle(req, claims))

    return H


def audit_to_stderr(rec):
    print(json.dumps(rec), file=sys.stderr, flush=True)


def serve(srv, tokens, host="127.0.0.1", port=0):
    return Server((host, port), make_handler(srv, tokens))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bind", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--context", default="kind-cka")
    ap.add_argument("--fake", action="store_true")
    a = ap.parse_args()
    with open(os.environ["MCP_TOKENS_FILE"]) as f:
        tokens = json.load(f)
    issuer = os.environ.get("MCP_ISSUER", "https://idp.example.test")
    if a.fake:
        cluster = {"pods": {"demo": [{"name": "web-1", "phase": "Running"}]}, "events": {"demo": []}}
    else:
        import kube
        cluster = kube.KubeCluster(a.context)
    serve(mcp_server.Server(cluster, issuer, audit_to_stderr), tokens, a.bind, a.port).serve_forever()
