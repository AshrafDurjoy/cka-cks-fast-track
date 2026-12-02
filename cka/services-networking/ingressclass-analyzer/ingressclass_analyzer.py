#!/usr/bin/env python3
"""IngressClass Analyzer. Status: not run"""
from __future__ import annotations
import json, sys
from typing import Any

def is_default_ingressclass(ic: dict) -> bool:
    return ic.get("metadata", {}).get("annotations", {}).get("ingressclass.kubernetes.io/is-default-class") == "true"

def get_controller(ic: dict) -> str:
    return ic.get("spec", {}).get("controller", "")

def diagnose_ingressclass_issue(error: str) -> dict[str, Any]:
    if "no matching" in error.lower(): return {"issue": "no_matching_class"}
    if "not found" in error.lower(): return {"issue": "class_not_found"}
    return {"issue": "unknown"}

def get_recommendations(diag: dict) -> list[str]:
    if diag.get("issue") == "no_matching_class": return ["No default IngressClass", "Create IngressClass or specify in Ingress"]
    return ["kubectl get ingressclass"]

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = {"debug": ["kubectl get ingressclass", "kubectl describe ingressclass <name>"]}
    print(json.dumps(result, indent=2) if args.json else "IngressClass Analyzer")
    sys.exit(0)

if __name__ == "__main__": main()
