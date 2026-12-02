#!/usr/bin/env python3
"""
ConfigMap/Secret Troubleshooter for Kubernetes

Diagnoses ConfigMap and Secret issues:
- Not found (wrong name/namespace)
- Key not found
- Permission denied
- Mount type issues

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import sys
from typing import Any


def get_mount_type(pod_spec: dict, name: str, resource_type: str) -> str:
    """Identify how ConfigMap/Secret is mounted."""
    # Check volumes
    for vol in pod_spec.get("volumes", []):
        if resource_type == "configmap" and vol.get("configMap", {}).get("name") == name:
            return "volume"
        if resource_type == "secret" and vol.get("secret", {}).get("secretName") == name:
            return "volume"

    # Check envFrom
    for container in pod_spec.get("containers", []):
        for envFrom in container.get("envFrom", []):
            if resource_type == "configmap" and envFrom.get("configMapRef", {}).get("name") == name:
                return "envFrom"
            if resource_type == "secret" and envFrom.get("secretRef", {}).get("name") == name:
                return "envFrom"

    return "unknown"


def diagnose_config_issue(error_message: str) -> dict[str, Any]:
    """Diagnose ConfigMap/Secret issue from error."""
    error_lower = error_message.lower()

    if "not found" in error_lower and "key" not in error_lower:
        return {
            "issue": "not_found",
            "detail": "ConfigMap or Secret not found",
        }

    if "key" in error_lower and "not found" in error_lower:
        return {
            "issue": "key_not_found",
            "detail": "Key not found in ConfigMap/Secret",
        }

    if "forbidden" in error_lower or "permission" in error_lower:
        return {
            "issue": "permission_denied",
            "detail": "RBAC permission denied",
        }

    if "optional" in error_lower:
        return {
            "issue": "optional_missing",
            "detail": "Optional ConfigMap/Secret is missing",
        }

    return {
        "issue": "unknown",
        "detail": "Unknown ConfigMap/Secret error",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")
    rtype = diagnosis.get("resource_type", "configmap")

    if issue == "not_found":
        recs.extend([
            f"{rtype.capitalize()} not found",
            f"Check name: kubectl get {rtype} -n <namespace>",
            "Verify namespace matches pod's namespace",
            f"Create if missing: kubectl create {rtype} <name> ...",
        ])

    elif issue == "key_not_found":
        recs.extend([
            "Key not found in ConfigMap/Secret",
            f"List keys: kubectl get {rtype} <name> -o yaml",
            "Check key spelling in pod spec",
            "Keys are case-sensitive",
        ])

    elif issue == "permission_denied":
        recs.extend([
            "RBAC permission denied",
            "Check ServiceAccount permissions",
            "kubectl auth can-i get secrets --as=system:serviceaccount:<ns>:<sa>",
        ])

    else:
        recs.extend([
            "kubectl get configmap,secret -n <namespace>",
            "kubectl describe pod <pod> | grep -A5 Events",
        ])

    return recs


def main():
    """Run ConfigMap/Secret troubleshooter from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="ConfigMap/Secret troubleshooter")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    result = {
        "mount_types": ["volume", "envFrom", "env.valueFrom"],
        "debug_commands": [
            "kubectl get configmap,secret -n <namespace>",
            "kubectl describe pod <pod> | grep -A10 Events",
            "kubectl get pod <pod> -o yaml | grep -A5 configMap",
            "kubectl get pod <pod> -o yaml | grep -A5 secret",
        ],
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("ConfigMap/Secret Troubleshooter")
        print("\nMount types:")
        for t in result["mount_types"]:
            print(f"  - {t}")
        print("\nDebug commands:")
        for cmd in result["debug_commands"]:
            print(f"  $ {cmd}")

    sys.exit(0)


if __name__ == "__main__":
    main()
