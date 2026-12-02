#!/usr/bin/env python3
"""
Kubelet Troubleshooter for Kubernetes

Diagnoses kubelet issues:
- Service status (running, stopped, failed)
- Certificate expiry
- API server connectivity
- Configuration errors
- CNI plugin issues

Sources (snippets):
- kubelet runs as systemd service on worker nodes
- Logs: journalctl -u kubelet
- Config: /var/lib/kubelet/config.yaml
- Kubeconfig: /etc/kubernetes/kubelet.conf

Status: not run (needs cluster for real kubelet tests)
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any


CONFIG_PATHS = {
    "config": "/var/lib/kubelet/config.yaml",
    "kubeconfig": "/etc/kubernetes/kubelet.conf",
    "bootstrap": "/etc/kubernetes/bootstrap-kubelet.conf",
    "pki": "/var/lib/kubelet/pki/",
}


def parse_systemctl_status(output: str) -> dict[str, Any]:
    """Parse systemctl status output."""
    result = {
        "raw": output,
        "status": "unknown",
    }

    output_lower = output.lower()
    if "active (running)" in output_lower:
        result["status"] = "running"
    elif "inactive (dead)" in output_lower:
        result["status"] = "stopped"
    elif "failed" in output_lower:
        result["status"] = "failed"

    return result


def get_config_path(config_type: str) -> str:
    """Get kubelet config file path."""
    return CONFIG_PATHS.get(config_type, f"/var/lib/kubelet/{config_type}")


def diagnose_kubelet_error(error_message: str) -> dict[str, Any]:
    """Diagnose kubelet error from log message."""
    error_lower = error_message.lower()

    if "certificate" in error_lower or "x509" in error_lower:
        return {
            "issue": "certificate_expired",
            "detail": "Kubelet certificate expired or invalid",
        }

    if "api" in error_lower and ("connect" in error_lower or "fail" in error_lower):
        return {
            "issue": "api_connection",
            "detail": "Cannot connect to API server",
        }

    if "config" in error_lower:
        return {
            "issue": "config_error",
            "detail": "Kubelet configuration error",
        }

    if "cni" in error_lower:
        return {
            "issue": "cni_error",
            "detail": "CNI plugin not initialized",
        }

    if "runtime" in error_lower:
        return {
            "issue": "runtime_error",
            "detail": "Container runtime error",
        }

    return {
        "issue": "unknown",
        "detail": "Unknown kubelet error",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "certificate_expired":
        recs.extend([
            "Kubelet certificate has expired",
            "On control plane: kubeadm certs renew all",
            "Delete and regenerate kubelet cert:",
            "  rm /var/lib/kubelet/pki/kubelet-client-current.pem",
            "  systemctl restart kubelet",
        ])

    elif issue == "api_connection":
        recs.extend([
            "Kubelet cannot connect to API server",
            "Check network: nc -zv <api-server-ip> 6443",
            "Check kubeconfig: cat /etc/kubernetes/kubelet.conf",
            "Check firewall rules",
        ])

    elif issue == "config_error":
        recs.extend([
            "Kubelet configuration error",
            "Validate config: kubelet --config=/var/lib/kubelet/config.yaml --dry-run",
            "Check YAML syntax",
            "Compare with working node's config",
        ])

    elif issue == "cni_error":
        recs.extend([
            "CNI plugin not initialized",
            "Check CNI config: ls /etc/cni/net.d/",
            "Check CNI binaries: ls /opt/cni/bin/",
            "Restart kubelet after fixing",
        ])

    else:
        recs.extend([
            "systemctl status kubelet",
            "journalctl -u kubelet -n 50 --no-pager",
            "cat /var/lib/kubelet/config.yaml",
        ])

    return recs


def analyze_kubelet(status_output: str = "", error_logs: str = "") -> dict[str, Any]:
    """Full kubelet analysis."""
    result = {
        "debug_commands": [
            "systemctl status kubelet",
            "journalctl -u kubelet -n 50",
            "cat /var/lib/kubelet/config.yaml",
            "cat /etc/kubernetes/kubelet.conf",
        ],
    }

    if status_output:
        result["service"] = parse_systemctl_status(status_output)

    if error_logs:
        result["diagnosis"] = diagnose_kubelet_error(error_logs)
        result["recommendations"] = get_recommendations(result["diagnosis"])

    return result


def main():
    """Run kubelet troubleshooter from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Kubelet troubleshooter")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--error", type=str, help="Diagnose error message")
    args = parser.parse_args()

    if args.error:
        diag = diagnose_kubelet_error(args.error)
        diag["recommendations"] = get_recommendations(diag)
        if args.json:
            print(json.dumps(diag, indent=2))
        else:
            print(f"Issue: {diag['issue']}")
            print(f"Detail: {diag['detail']}")
            print("Recommendations:")
            for rec in diag["recommendations"]:
                print(f"  - {rec}")
        sys.exit(0)

    # Demo
    result = analyze_kubelet()
    result["demo"] = True
    result["config_paths"] = CONFIG_PATHS

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Kubelet Troubleshooter (demo)")
        print("\nConfig Paths:")
        for name, path in CONFIG_PATHS.items():
            print(f"  {name}: {path}")
        print("\nDebug Commands:")
        for cmd in result["debug_commands"]:
            print(f"  $ {cmd}")

    sys.exit(0)


if __name__ == "__main__":
    main()
