"""Check where a Job's pods landed against its topology request. Status: unit tested.
Input: pods as {name, node}, nodes as {node: {label: value}}. Real input comes from
`kubectl get pods -o json` and `kubectl get nodes -o json` (see tests/functional.sh).

  python3 ai-infra/kueue-tas/placement.py pods.json nodes.json --required lab.example.com/topology-rack
"""

import argparse
import json
import sys


def domains(pods, nodes, level):
    seen = {}
    for p in pods:
        if not p.get("node"):
            continue
        value = nodes.get(p["node"], {}).get(level, "<missing>")
        seen.setdefault(value, []).append(p["name"])
    return seen


def check(pods, nodes, required=None, preferred=None):
    out = []
    unplaced = [p["name"] for p in pods if not p.get("node")]
    if unplaced:
        out.append(f"not scheduled yet: {', '.join(unplaced)}")
    if required:
        d = domains(pods, nodes, required)
        if len(d) > 1:
            out.append(f"required one {required}, got {len(d)}: {sorted(d)}")
    if preferred:
        d = domains(pods, nodes, preferred)
        if len(d) > 1:
            out.append(f"note: preferred one {preferred}, spread over {len(d)} (allowed, slower)")
    return out


def errors(findings):
    return [f for f in findings if not f.startswith("note:")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pods")
    ap.add_argument("nodes")
    ap.add_argument("--required")
    ap.add_argument("--preferred")
    a = ap.parse_args()
    with open(a.pods) as f, open(a.nodes) as g:
        found = check(json.load(f), json.load(g), a.required, a.preferred)
    print("\n".join(found) or "OK")
    sys.exit(1 if errors(found) else 0)
