"""Idle GPU report and reaper. Prints idle pods, the plan and team cost. With --apply-plan it prints the
kubectl calls for scale-to-zero items (annotate, then scale the owning Deployment); with --apply it runs
them. Never touches training, inference or keep-annotated pods. Status: unit tested; kubectl not run.

  python3 finops/gpu-idle/report.py finops/gpu-idle/fake/samples.json --rate 3.0
  python3 finops/gpu-idle/report.py samples.json --apply-plan --context kind-cka
"""

import argparse
import json
import subprocess

import idle


def argvs(item, context, owner=None):
    parts = item["pod"].split("-")
    owner = owner or ("-".join(parts[:-2]) if len(parts) >= 3 else item["pod"])
    base = ["kubectl", "--context", context, "-n", item["namespace"]]
    return [base + ["annotate", "deployment", owner, "--overwrite", f"gpu-idle/scaled-at-idle-s={item['idle_s']}"],
            base + ["scale", "deployment", owner, "--replicas=0"]]


def main(argv=None, runner=subprocess.run, out=print):
    ap = argparse.ArgumentParser()
    ap.add_argument("samples")
    ap.add_argument("--rate", type=float, default=3.0, help="cost per GPU hour")
    ap.add_argument("--window-min", type=int, default=60)
    ap.add_argument("--grace-min", type=int, default=120)
    ap.add_argument("--context", default="kind-cka")
    ap.add_argument("--owner", help="Deployment name to scale (default: pod name minus the two hash parts)")
    ap.add_argument("--apply-plan", action="store_true")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    with open(a.samples) as f:
        samples = json.load(f)
    plan = idle.reap_plan(idle.find_idle(samples, a.window_min * 60), a.grace_min * 60)
    for p in plan:
        out(f"{p['namespace']}/{p['pod']} ({p['kind']}, team {p['team']}, {p['gpus']} GPU): "
            f"idle {p['idle_s'] // 60} min -> {p['action']}")
    for team, c in sorted(idle.cost_report(samples, a.rate).items()):
        out(f"team {team}: allocated {c['allocated_gpu_h']:.1f} GPU h, used {c['used_gpu_h']:.1f}, "
            f"idle cost {c['idle_cost']:.2f}")
    calls = []
    if a.apply_plan or a.apply:
        for p in plan:
            if p["action"] == "scale-to-zero":
                for cmd in argvs(p, a.context, a.owner):
                    calls.append(cmd)
                    out(("run: " if a.apply else "would run: ") + " ".join(cmd))
                    if a.apply:
                        runner(cmd, check=True, capture_output=True, text=True, timeout=30)
    return plan, calls


if __name__ == "__main__":
    main()
