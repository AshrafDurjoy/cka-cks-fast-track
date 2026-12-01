"""Read-only Kubernetes backend for the MCP server: kubectl with a list argv (never a shell), a fixed
context, and only get on pods and events. Status: unit tested with a fake runner; real kubectl not run.
Run it under a ServiceAccount bound to deploy/rbac.yaml so the API server enforces read-only too.
"""

import json
import subprocess

KINDS = {"pods": "pods", "events": "events"}


def _pod(o):
    return {"name": o["metadata"]["name"], "phase": o.get("status", {}).get("phase", "Unknown")}


def _event(o):
    return {"reason": o.get("reason", ""), "message": o.get("message", ""),
            "object": o.get("involvedObject", {}).get("name", "")}


class _View:
    def __init__(self, cluster, kind):
        self.cluster, self.kind = cluster, kind

    def get(self, namespace, default=None):
        return self.cluster.list(self.kind, namespace)


class KubeCluster:
    def __init__(self, context, run=subprocess.run, timeout=10):
        self.context, self.run, self.timeout = context, run, timeout

    def argv(self, kind, namespace):
        return ["kubectl", "--context", self.context, "-n", namespace, "get", KINDS[kind], "-o", "json"]

    def list(self, kind, namespace):
        p = self.run(self.argv(kind, namespace), capture_output=True, text=True, timeout=self.timeout, check=False)
        if p.returncode != 0:
            return [{"error": "kubectl failed", "detail": p.stderr.strip()[:200]}]
        items = json.loads(p.stdout).get("items", [])
        return [(_pod if kind == "pods" else _event)(o) for o in items]

    def __getitem__(self, kind):
        return _View(self, kind)
