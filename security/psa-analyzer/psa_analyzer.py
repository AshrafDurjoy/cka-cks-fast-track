#!/usr/bin/env python3
"""Pod Security Admission Analyzer for Kubernetes.
PSA levels: privileged, baseline, restricted. Modes: enforce, audit, warn.
Status: not run"""
from __future__ import annotations
import json, sys
from typing import Any

PSA_LEVELS = ["privileged", "baseline", "restricted"]
PSA_MODES = ["enforce", "audit", "warn"]

def check_psa_violation(pod_spec: dict[str, Any], level: str) -> dict[str, Any]:
    sc = pod_spec.get("securityContext", {})
    if level == "restricted":
        if sc.get("privileged"): return {"compliant": False, "violation": "privileged=true"}
        if sc.get("runAsUser") == 0: return {"compliant": False, "violation": "runAsUser=0"}
    return {"compliant": True}

def get_recommendations(diag: dict[str, Any]) -> list[str]:
    issue = diag.get("issue", "")
    if "privileged" in issue: return ["Pod requests privileged mode", "Remove: privileged: true"]
    if "root" in issue: return ["Pod runs as root", "Set: runAsNonRoot: true"]
    return ["Check namespace labels: kubectl get ns <ns> --show-labels"]

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = {"levels": PSA_LEVELS, "modes": PSA_MODES, "debug": ["kubectl get ns <ns> --show-labels", "kubectl label ns <ns> pod-security.kubernetes.io/enforce=restricted"]}
    print(json.dumps(result, indent=2) if args.json else f"PSA Analyzer\nLevels: {PSA_LEVELS}\nModes: {PSA_MODES}")
    sys.exit(0)

if __name__ == "__main__": main()
