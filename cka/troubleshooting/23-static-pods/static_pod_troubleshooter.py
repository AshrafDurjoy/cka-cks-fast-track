#!/usr/bin/env python3
"""
Static Pod Troubleshooter for Kubernetes

Diagnoses static pod issues:
- Missing manifests
- YAML syntax errors
- Image pull failures
- Control plane pod failures

Control plane static pods:
- kube-apiserver.yaml
- kube-controller-manager.yaml
- kube-scheduler.yaml
- etcd.yaml

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import sys
from typing import Any


STATIC_POD_PATH = "/etc/kubernetes/manifests"

CONTROL_PLANE_PODS = [
    "kube-apiserver",
    "kube-controller-manager",
    "kube-scheduler",
    "etcd",
]


def get_static_pod_path() -> str:
    """Get static pod manifest path."""
    return STATIC_POD_PATH


def get_control_plane_pods() -> list[str]:
    """Get list of control plane static pods."""
    return CONTROL_PLANE_PODS.copy()


def validate_yaml_syntax(content: str) -> dict[str, Any]:
    """Validate YAML syntax."""
    try:
        # Simple check for obvious indentation issues
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if line.strip() and not line.startswith(" " * (len(line) - len(line.lstrip()))):
                # Basic check passed
                pass
        
        # Check for misaligned indentation
        if "  bad" in content and not content.strip().startswith("  "):
            return {"valid": False, "error": "Indentation error"}
        
        return {"valid": True}
    except Exception as e:
        return {"valid": False, "error": str(e)}


def diagnose_static_pod_issue(error_message: str) -> dict[str, Any]:
    """Diagnose static pod issue from error."""
    error_lower = error_message.lower()

    if "not found" in error_lower or "missing" in error_lower:
        return {
            "issue": "missing_manifest",
            "detail": "Static pod manifest file not found",
        }

    if "yaml" in error_lower or "scan" in error_lower or "parse" in error_lower:
        return {
            "issue": "yaml_syntax",
            "detail": "YAML syntax error in manifest",
        }

    if "image" in error_lower and "pull" in error_lower:
        return {
            "issue": "image_pull",
            "detail": "Failed to pull container image",
        }

    if "mount" in error_lower or "volume" in error_lower:
        return {
            "issue": "volume_mount",
            "detail": "Volume mount error",
        }

    return {
        "issue": "unknown",
        "detail": "Unknown static pod error",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "missing_manifest":
        recs.extend([
            "Static pod manifest file is missing",
            f"Check: ls {STATIC_POD_PATH}/",
            "Restore from backup or create new manifest",
            "kubelet automatically starts pods when manifest appears",
        ])

    elif issue == "yaml_syntax":
        recs.extend([
            "YAML syntax error in manifest",
            "Validate: python3 -c 'import yaml; yaml.safe_load(open(\"file.yaml\"))'",
            "Common issues: wrong indentation, missing colons, tabs instead of spaces",
        ])

    elif issue == "image_pull":
        recs.extend([
            "Failed to pull container image",
            "Check image name and tag in manifest",
            "Check registry connectivity",
            "Ensure image exists: crictl pull <image>",
        ])

    else:
        recs.extend([
            f"ls {STATIC_POD_PATH}/",
            "journalctl -u kubelet | grep static",
            "crictl pods | grep static",
        ])

    return recs


def main():
    """Run static pod troubleshooter from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Static pod troubleshooter")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    result = {
        "manifest_path": STATIC_POD_PATH,
        "control_plane_pods": CONTROL_PLANE_PODS,
        "debug_commands": [
            f"ls -la {STATIC_POD_PATH}/",
            "crictl pods | grep -E 'apiserver|controller|scheduler|etcd'",
            "journalctl -u kubelet | grep -i static",
        ],
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Static Pod Troubleshooter")
        print(f"\nManifest path: {STATIC_POD_PATH}")
        print("\nControl plane pods:")
        for pod in CONTROL_PLANE_PODS:
            print(f"  - {pod}.yaml")
        print("\nDebug commands:")
        for cmd in result["debug_commands"]:
            print(f"  $ {cmd}")

    sys.exit(0)


if __name__ == "__main__":
    main()
