#!/usr/bin/env python3
"""Turn an evidence folder from capture.py into a draft postmortem in Markdown. Status: unit tested on fixture text.

The draft states what the evidence shows (unhealthy pods, services with no ready endpoints, warning events,
failed or changed evidence). It never states a root cause: that section is left for a person, with a prompt
to write each cause as a hypothesis and name the check that would confirm it.

kubectl column layouts are from memory of `kubectl get -o wide`, not checked against a cluster.

Use:  python3 postmortem.py ./evidence/shop-1700000000 > postmortem.md      (not run)
"""

import hashlib
import json
import os
import re
import sys
import time

OK_STATUS = {"Running", "Completed", "Succeeded"}


def _rows(text):
    lines = [l for l in text.splitlines() if l.strip()]
    if lines and lines[0].split()[0] in ("NAME", "LAST"):
        lines = lines[1:]
    return [l.split() for l in lines]


def unhealthy_pods(pods_text):
    out = []
    for r in _rows(pods_text):
        if len(r) < 3:
            continue
        name, ready, status = r[0], r[1], r[2]
        have, _, want = ready.partition("/")
        not_ready = status == "Running" and have != want
        if status not in OK_STATUS or not_ready:
            out.append({"name": name, "ready": ready, "status": status if not not_ready else "Running but not ready"})
    return out


def services_without_endpoints(slices_text):
    """Slice names look like <service>-<5 chars>; ENDPOINTS is the fourth column."""
    out = []
    for r in _rows(slices_text):
        if len(r) >= 4 and r[3] in ("<unset>", "<none>"):
            svc = re.sub(r"-[a-z0-9]{5}$", "", r[0])
            if svc not in out:
                out.append(svc)
    return out


def warning_events(events_text):
    out = []
    for r in _rows(events_text):
        if len(r) >= 5 and r[1] == "Warning":
            out.append({"age": r[0], "reason": r[2], "object": r[3], "message": " ".join(r[4:])})
    return out


def _read(folder, name):
    try:
        with open(os.path.join(folder, name + ".txt"), encoding="utf-8", errors="replace") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def _integrity(folder, manifest):
    changed, missing, failed = [], [], []
    for c in manifest.get("commands", []):
        name = c["name"]
        if c.get("rc", 0) != 0:
            failed.append(name)
            continue
        if name == "pods-json":
            continue
        path = os.path.join(folder, name + ".txt")
        if not os.path.exists(path):
            missing.append(name + ".txt")
            continue
        with open(path, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != c.get("sha256"):
                changed.append(name + ".txt")
    return changed, missing, failed


def build(folder):
    with open(os.path.join(folder, "manifest.json")) as f:
        manifest = json.load(f)
    ns = manifest.get("namespace", "?")
    stamp = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(manifest.get("captured_at", 0)))
    changed, missing, failed = _integrity(folder, manifest)
    pods = unhealthy_pods(_read(folder, "pods"))
    nosvc = services_without_endpoints(_read(folder, "endpointslices"))
    warns = warning_events(_read(folder, "events"))

    md = [f"# Postmortem draft: namespace {ns}", "",
          f"Evidence captured {stamp}. Everything below the evidence section is for a person to write.", "",
          "## Evidence integrity", ""]
    if not (changed or missing or failed):
        md.append("All files match the checksums in the manifest.")
    for n in changed:
        md.append(f"- CHANGED SINCE CAPTURE: {n}")
    for n in missing:
        md.append(f"- MISSING: {n}")
    for n in failed:
        md.append(f"- Command failed at capture time: {n}")
    md += ["", "## What the evidence shows", "", "Pods not healthy:", ""]
    md += [f"- {p['name']}: {p['status']} (ready {p['ready']})" for p in pods] or ["- none"]
    md += ["", "Restarted pods (previous logs captured): " + (", ".join(manifest.get("restarted_pods", [])) or "none"),
           "", "Services with no ready endpoints:", ""]
    md += [f"- {s}" for s in nosvc] or ["- none"]
    md += ["", "Warning events, oldest first:", ""]
    md += [f"- {e['age']} ago, {e['object']}, {e['reason']}: {e['message']}" for e in warns] or ["- none"]
    md += ["", "## Timeline", "", "TO FILL: when it started, when it was noticed, when it was fixed. Events above give the order, not the clock.",
           "", "## Root cause", "",
           "TO FILL: write each cause as a hypothesis and name the check that would confirm or rule it out. "
           "The evidence above is a starting point, not a verdict.", "",
           "## Contributing factors", "", "TO FILL", "", "## What went well", "", "TO FILL", "", "## Actions", "",
           "TO FILL: each action needs an owner and a date.", ""]
    return "\n".join(md)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: postmortem.py <evidence-folder>")
    print(build(sys.argv[1]))
