"""MCP over stdio: one JSON-RPC message per line in, one per line out (how a local agent launches a tool
server). Claims come from MCP_CLAIMS (JSON) because the local user is the caller. Notifications (no id)
get no reply. Audit records go to stderr so stdout stays protocol only. Status: tested with pipes.

  MCP_CLAIMS='{"iss":"https://idp.example.test","sub":"me","role":"sre"}' python3 stdio.py --context kind-cka
"""

import argparse
import json
import os
import sys

import mcp_server


def run(srv, claims, inp, out):
    for line in inp:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        else:
            if "id" not in req:
                continue
            resp = srv.handle(req, claims)
        out.write(json.dumps(resp) + "\n")
        out.flush()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--context", default="kind-cka")
    a = ap.parse_args()
    import kube
    claims = json.loads(os.environ["MCP_CLAIMS"])
    srv = mcp_server.Server(kube.KubeCluster(a.context), claims["iss"],
                            lambda r: print(json.dumps(r), file=sys.stderr, flush=True))
    run(srv, claims, sys.stdin, sys.stdout)
