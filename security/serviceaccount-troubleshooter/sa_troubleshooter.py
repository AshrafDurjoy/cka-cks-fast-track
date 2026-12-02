#!/usr/bin/env python3
"""ServiceAccount Troubleshooter for Kubernetes. Status: not run"""
from __future__ import annotations
import json, sys
from typing import Any

TOKEN_PATH = "/var/run/secrets/kubernetes.io/serviceaccount/token"

def get_default_sa() -> str: return "default"
def get_token_path() -> str: return TOKEN_PATH

def diagnose_sa_issue(error: str) -> dict[str, Any]:
    e = error.lower()
    if "not found" in e: return {"issue": "not_found"}
    if "forbidden" in e: return {"issue": "rbac_denied"}
    if "token" in e: return {"issue": "token_missing"}
    return {"issue": "unknown"}

def get_recommendations(diag: dict[str, Any]) -> list[str]:
    issue = diag.get("issue", "")
    if issue == "not_found": return ["ServiceAccount not found", "Create: kubectl create sa <name>"]
    if issue == "rbac_denied": return ["RBAC denied", "Check Role/RoleBinding or ClusterRole/ClusterRoleBinding"]
    if issue == "token_missing": return ["Token missing", "Check automountServiceAccountToken"]
    return ["kubectl get sa", "kubectl describe sa <name>"]

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = {"token_path": TOKEN_PATH, "debug": ["kubectl get sa", "kubectl auth can-i --list --as=system:serviceaccount:<ns>:<sa>"]}
    print(json.dumps(result, indent=2) if args.json else f"SA Troubleshooter\nToken: {TOKEN_PATH}")
    sys.exit(0)

if __name__ == "__main__": main()
