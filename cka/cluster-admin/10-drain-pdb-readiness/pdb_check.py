#!/usr/bin/env python3
"""Pre-drain checker for PodDisruptionBudgets. Status: unit tested on fixture JSON, never run on a cluster.

Reads `kubectl get pods,pdb -A -o json` and says which budgets would stop `kubectl drain` or a managed node-pool upgrade:
- no-disruption-allowed: the budget leaves no room (for example minAvailable equals the replica count, or one replica with
  minAvailable 1).
- unready-pod-uses-budget: the budget has no room because a pod is not Ready; fix or remove that pod first.
- overlapping-pdbs: one pod is selected by more than one budget in its namespace. The eviction API refuses such pods
  (AKS troubleshooting guide, search snippet, page not opened).
- matches-no-pods (warning): a budget selects nothing.
- status-disagrees (warning): status.disruptionsAllowed differs from what the spec gives, so the controller may be behind.

Not covered: a budget cannot stop node pressure, shutdown or hardware failure, because those skip the Eviction API
(oneuptime guide, snippet). Percent rounding (up) and the field names are from memory; the Kubernetes PDB docs page opened
returned only navigation, so none of this is checked against it.

Use:  kubectl get pods,pdb -A -o json | python3 pdb_check.py      (not run; exit 1 when a blocker is found)
"""

import json
import math
import sys
from collections import defaultdict


def selects(selector, labels):
    """Kubernetes label-selector semantics: null matches nothing, empty matches everything."""
    if selector is None:
        return False
    for k, v in (selector.get("matchLabels") or {}).items():
        if labels.get(k) != v:
            return False
    for e in selector.get("matchExpressions") or []:
        key, op, vals = e.get("key"), e.get("operator"), e.get("values") or []
        if op == "In" and labels.get(key) not in vals:
            return False
        if op == "NotIn" and key in labels and labels[key] in vals:
            return False
        if op == "Exists" and key not in labels:
            return False
        if op == "DoesNotExist" and key in labels:
            return False
    return True


def _count(v, total):
    if isinstance(v, str) and v.endswith("%"):
        return math.ceil(float(v[:-1]) * total / 100)
    return int(v)


def allowed_disruptions(spec, total, healthy):
    if spec.get("minAvailable") is not None:
        desired = _count(spec["minAvailable"], total)
    elif spec.get("maxUnavailable") is not None:
        desired = total - _count(spec["maxUnavailable"], total)
    else:
        return healthy
    return max(0, healthy - desired)


def _live(p):
    md, st = p.get("metadata", {}), p.get("status", {})
    return not md.get("deletionTimestamp") and st.get("phase") not in ("Succeeded", "Failed")


def _ready(p):
    return any(c.get("type") == "Ready" and c.get("status") == "True" for c in p.get("status", {}).get("conditions", []))


def check(data):
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("expected a kubectl List with an items array")
    pods, pdbs = defaultdict(list), defaultdict(list)
    for it in data["items"]:
        ns = it.get("metadata", {}).get("namespace", "")
        if it.get("kind") == "Pod" and _live(it):
            pods[ns].append(it)
        elif it.get("kind") == "PodDisruptionBudget":
            pdbs[ns].append(it)

    findings = []

    def add(sev, kind, ns, name, detail):
        findings.append({"severity": sev, "kind": kind, "namespace": ns, "pdb": name, "detail": detail})

    for ns, budgets in pdbs.items():
        covered = defaultdict(list)  # pod name -> budgets
        for b in budgets:
            name, spec = b["metadata"]["name"], b.get("spec", {})
            matched = [p for p in pods[ns] if selects(spec.get("selector"), p["metadata"].get("labels", {}))]
            for p in matched:
                covered[p["metadata"]["name"]].append(name)
            total = len(matched)
            if total == 0:
                add("warn", "matches-no-pods", ns, name, "the selector matches no running pods")
                continue
            unready = [p["metadata"]["name"] for p in matched if not _ready(p)]
            healthy = total - len(unready)
            allowed = allowed_disruptions(spec, total, healthy)
            if allowed == 0:
                if unready:
                    add("block", "unready-pod-uses-budget", ns, name,
                        f"{healthy} of {total} pods are Ready and the budget needs more; unready: {', '.join(sorted(unready))}")
                else:
                    add("block", "no-disruption-allowed", ns, name,
                        f"{total} pod{'s' if total != 1 else ''} selected, all Ready, and the budget allows 0 evictions")
            status_allowed = b.get("status", {}).get("disruptionsAllowed")
            if status_allowed is not None and status_allowed != allowed:
                add("warn", "status-disagrees", ns, name,
                    f"status says {status_allowed} allowed, the spec gives {allowed}; the controller may be behind")
        groups = defaultdict(list)
        for pod_name, names in covered.items():
            if len(names) > 1:
                groups[tuple(sorted(names))].append(pod_name)
        for names, pod_names in groups.items():
            add("block", "overlapping-pdbs", ns, "+".join(names),
                f"budgets {', '.join(names)} all select {', '.join(sorted(pod_names)[:5])}"
                + (" and more" if len(pod_names) > 5 else "") + "; the eviction API refuses these pods")
    findings.sort(key=lambda f: (f["severity"] != "block", f["namespace"], f["pdb"], f["kind"]))
    return findings


def report(data):
    findings = check(data)
    blocks = [f for f in findings if f["severity"] == "block"]
    if not findings:
        return "No drain blockers found.\n", 0
    out = [f"{len(blocks)} blocker{'s' if len(blocks) != 1 else ''}, {len(findings) - len(blocks)} warning(s)."]
    if not blocks:
        out.append("No drain blockers found.")
    for f in findings:
        out.append(f"{f['severity'].upper():5} {f['kind']:26} {f['namespace']}/{f['pdb']}: {f['detail']}")
    return "\n".join(out) + "\n", 1 if blocks else 0


if __name__ == "__main__":
    try:
        text, code = report(json.load(sys.stdin))
    except ValueError as e:
        sys.exit(f"pdb_check: {e}")
    sys.stdout.write(text)
    sys.exit(code)
