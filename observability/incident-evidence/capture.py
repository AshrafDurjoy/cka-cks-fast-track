#!/usr/bin/env python3
"""Capture incident evidence from a namespace before it expires. Status: unit tested with a fake runner, never run on a cluster.

Why: sweep cycle 1 of the second 4-hour loop found a postmortem guide saying that pod events expire on a
one-hour default TTL and the logs of a crashed container are overwritten by the next restart (squareops
postmortem template, search snippet, page not opened). So the evidence for a postmortem must be copied out
within the hour. This tool copies it with read-only kubectl calls and writes a manifest with a checksum per file.

Safety rules, all tested:
- Only read verbs (get, describe, logs, top, events). Anything else raises ValueError.
- Never reads Secrets, in any form of the resource list.
- The namespace and pod names must be valid Kubernetes names, so nothing odd reaches a file path or a command.
- kubectl runs without a shell.
- One failed command is recorded in the manifest and the rest still run.
- `describe` output can show environment variable values. Read the folder before sharing it.

Use:  python3 capture.py shop --out ./evidence [--context kind-cka]      (not run)
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time

READ_VERBS = {"get", "describe", "logs", "top", "events"}
NS_RE = re.compile(r"^[a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?$")
POD_RE = re.compile(r"^[a-z0-9]([-a-z0-9.]{0,251}[a-z0-9])?$")


def check_args(args):
    """Refuse any kubectl call that is not a plain read, or that touches Secrets."""
    if not args or not all(isinstance(a, str) for a in args):
        raise ValueError("empty or non-string kubectl arguments")
    if args[0] not in READ_VERBS:
        raise ValueError(f"verb {args[0]!r} is not read-only")
    for a in args[1:]:
        for part in a.lower().split(","):
            if part.startswith("secret") or part.endswith("/secret") or part.startswith("secrets/"):
                raise ValueError("secrets are never read")
    return args


def _ns(ns):
    if not isinstance(ns, str) or not NS_RE.match(ns):
        raise ValueError(f"bad namespace {ns!r}")
    return ns


def _pod(name):
    if not isinstance(name, str) or not POD_RE.match(name) or ".." in name:
        raise ValueError(f"bad pod name {name!r}")
    return name


def plan(namespace, restarted):
    """The ordered list of {name, args} to run. `restarted` are pods whose containers restarted."""
    ns = _ns(namespace)
    steps = [
        {"name": "events", "args": ["get", "events", "-n", ns, "--sort-by=.lastTimestamp", "-o", "wide"]},
        {"name": "pods", "args": ["get", "pods", "-n", ns, "-o", "wide"]},
        {"name": "services", "args": ["get", "services", "-n", ns, "-o", "wide"]},
        {"name": "endpointslices", "args": ["get", "endpointslices", "-n", ns, "-o", "wide"]},
    ]
    for pod in restarted:
        p = _pod(pod)
        steps.append({"name": f"describe-{p}", "args": ["describe", "pod", p, "-n", ns]})
        steps.append({"name": f"logs-{p}", "args": ["logs", p, "-n", ns, "--all-containers", "--tail=2000"]})
        steps.append({"name": f"logs-previous-{p}",
                      "args": ["logs", p, "-n", ns, "--all-containers", "--previous", "--tail=2000"]})
    for s in steps:
        check_args(s["args"])
    return steps


def restarted_pods(pods_json):
    """Names of pods with any container (or init container) restart, from `kubectl get pods -o json`."""
    try:
        items = json.loads(pods_json).get("items", [])
    except (ValueError, AttributeError):
        return []
    out = []
    for it in items:
        st = it.get("status", {}) or {}
        counts = [c.get("restartCount", 0) for c in (st.get("containerStatuses") or []) + (st.get("initContainerStatuses") or [])]
        name = (it.get("metadata") or {}).get("name", "")
        if any(counts) and POD_RE.match(name or "") and ".." not in name:
            out.append(name)
    return out


def capture(namespace, out_dir, runner, now=time.time):
    """Run the plan with `runner(args) -> (rc, stdout, stderr)`; write one file per step plus manifest.json."""
    ns = _ns(namespace)
    stamp = int(now())
    folder = os.path.join(out_dir, f"{ns}-{stamp}")
    os.makedirs(folder, exist_ok=True)
    commands = []

    list_args = check_args(["get", "pods", "-n", ns, "-o", "json"])
    rc, out, err = runner(list_args)
    restarted = restarted_pods(out) if rc == 0 else []
    commands.append({"name": "pods-json", "args": list_args, "rc": rc, "sha256": hashlib.sha256(out.encode()).hexdigest(),
                     "bytes": len(out.encode()), "stderr": err[:300]})

    for step in plan(ns, restarted):
        rc, out, err = runner(step["args"])
        data = out.encode()
        with open(os.path.join(folder, step["name"] + ".txt"), "wb") as f:
            f.write(data)
        commands.append({"name": step["name"], "args": step["args"], "rc": rc,
                         "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "stderr": err[:300]})

    manifest = {"namespace": ns, "captured_at": stamp, "restarted_pods": restarted, "commands": commands}
    with open(os.path.join(folder, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    return manifest


def kubectl_runner(context=None, timeout=60):
    def run(args):
        cmd = ["kubectl"] + (["--context", context] if context else []) + list(args)
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, shell=False)
        except (OSError, subprocess.TimeoutExpired) as e:
            return 1, "", str(e)
        return p.returncode, p.stdout, p.stderr
    return run


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("namespace")
    ap.add_argument("--out", default="./evidence")
    ap.add_argument("--context")
    a = ap.parse_args(argv)
    m = capture(a.namespace, a.out, kubectl_runner(a.context))
    bad = [c["name"] for c in m["commands"] if c["rc"] != 0]
    print(f"captured {len(m['commands'])} commands into {a.out}; failed: {bad or 'none'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
