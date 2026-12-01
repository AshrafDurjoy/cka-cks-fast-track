"""Remediation: turn the planner's steps into kubectl calls. Prints by default; --apply runs only the
steps whose `when` is "now". Never deletes nodes, never uses a shell. Status: unit tested with a fake
runner; kubectl not run here.

  python3 remediate.py decisions.json nodes.json                 # print the plan
  python3 remediate.py decisions.json nodes.json --apply --context kind-cka
"""

import argparse
import json
import subprocess

import health


def argvs(step, context):
    base = ["kubectl", "--context", context]
    out = []
    for verb in step["do"]:
        if verb == "cordon":
            out.append(base + ["cordon", step["node"]])
        elif verb == "drain":
            out.append(base + ["drain", step["node"], "--ignore-daemonsets", "--delete-emptydir-data",
                               "--timeout=10m"])
        elif verb == "uncordon":
            out.append(base + ["uncordon", step["node"]])
    return out  # reset, review and ticket steps are human or vendor actions: printed, not run


def execute(steps, context, apply, runner=subprocess.run):
    ran = []
    for step in steps:
        if step["when"] != "now":
            continue
        for argv in argvs(step, context):
            if apply:
                runner(argv, check=True, capture_output=True, text=True, timeout=900)
            ran.append(argv)
    return ran


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("decisions")
    ap.add_argument("nodes")
    ap.add_argument("--context", default="kind-cka")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--max-drain-fraction", type=float, default=0.1)
    a = ap.parse_args()
    with open(a.decisions) as f, open(a.nodes) as g:
        steps = health.plan(json.load(f), json.load(g), a.max_drain_fraction)
    for s in steps:
        print(f"{s['node']}: {s['action']} ({s['when']}) do {', '.join(s['do'])}; why: {'; '.join(s['why'])}")
        if s["action"] == "rma":
            print(health.rma_ticket(s["node"], {"action": "rma", "reasons": s["why"]}, serial="SERIAL", gpu="see log"))
    for argv in execute(steps, a.context, a.apply):
        print(("ran: " if a.apply else "would run: ") + " ".join(argv))
