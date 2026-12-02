"""Node agent: read the kernel log, classify GPU signals, publish a GPUHealthy node condition.
NVSentinel and the EKS node monitoring agent use the same idea (a node condition that remediation
watches). Status: unit tested with a fake runner; kubectl not run here. Prints the kubectl call unless
--apply. Runs as a DaemonSet with permission to patch nodes/status only.

  python3 agent.py --node gpu-a1 --log fake/kern.log            # dry run
  python3 agent.py --node gpu-a1 --log /host/var/log/kern.log --apply --json decisions.json
"""

import argparse
import json
import subprocess
import time

import health

UNHEALTHY = {"reset", "drain", "rma"}


def condition(decision, now=None):
    now = now or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    bad = decision["action"] in UNHEALTHY
    return {"type": "GPUHealthy", "status": "False" if bad else "True",
            "reason": f"GPU{decision['action'].capitalize()}" if bad else "NoGPUFaults",
            "message": "; ".join(decision["reasons"])[:1024] or "no GPU signals",
            "lastHeartbeatTime": now, "lastTransitionTime": now}


def patch_argv(context, node, cond):
    body = json.dumps({"status": {"conditions": [cond]}})
    return ["kubectl", "--context", context, "patch", "node", node, "--subresource=status",
            "--type=strategic", "-p", body]


def run(node, lines, context, apply, runner=subprocess.run):
    sigs = [s for s in (health.parse_kernel_line(node, ln, ts=i) for i, ln in enumerate(lines)) if s]
    decision = health.classify(sigs).get(node, {"action": "none", "reasons": []})
    argv = patch_argv(context, node, condition(decision))
    if apply:
        runner(argv, check=True, capture_output=True, text=True, timeout=20)
    return decision, argv


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--node", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--context", default="kind-cka")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--json", help="write {node: decision} here for remediate.py")
    a = ap.parse_args()
    with open(a.log) as f:
        d, argv = run(a.node, f, a.context, a.apply)
    print(json.dumps(d))
    if not a.apply:
        print("would run:", " ".join(argv[:-1]), "'" + argv[-1] + "'")
    if a.json:
        with open(a.json, "w") as f:
            json.dump({a.node: d}, f)
