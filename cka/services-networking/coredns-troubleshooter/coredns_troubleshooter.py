#!/usr/bin/env python3
"""
CoreDNS Troubleshooter for Kubernetes

Diagnoses CoreDNS issues:
- Pods not ready
- Service kube-dns missing
- Corefile configuration errors
- Upstream DNS issues

Sources (snippets):
- CoreDNS runs in kube-system namespace
- Service name: kube-dns (not coredns)
- Default ClusterIP: 10.96.0.10 (varies by cluster)
- ConfigMap: coredns in kube-system

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import sys
from typing import Any


COREDNS_DEFAULTS = {
    "namespace": "kube-system",
    "deployment": "coredns",
    "service": "kube-dns",
    "configmap": "coredns",
    "default_ip": "10.96.0.10",
}


def get_coredns_service_ip() -> str:
    """Get default CoreDNS service IP."""
    return COREDNS_DEFAULTS["default_ip"]


def get_coredns_configmap() -> str:
    """Get CoreDNS configmap name."""
    return COREDNS_DEFAULTS["configmap"]


def diagnose_coredns_issue(error_message: str) -> dict[str, Any]:
    """Diagnose CoreDNS issue from error."""
    error_lower = error_message.lower()

    if "not ready" in error_lower or "pending" in error_lower:
        return {
            "issue": "pods_not_ready",
            "detail": "CoreDNS pods are not ready",
        }

    if "service" in error_lower and ("not found" in error_lower or "missing" in error_lower):
        return {
            "issue": "service_missing",
            "detail": "kube-dns service is missing",
        }

    if "corefile" in error_lower or "config" in error_lower:
        return {
            "issue": "config_error",
            "detail": "CoreDNS Corefile configuration error",
        }

    if "upstream" in error_lower or "resolve" in error_lower:
        return {
            "issue": "upstream_dns",
            "detail": "Cannot reach upstream DNS servers",
        }

    return {
        "issue": "unknown",
        "detail": "Unknown CoreDNS error",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "pods_not_ready":
        recs.extend([
            "CoreDNS pods are not ready",
            "kubectl get pods -n kube-system -l k8s-app=kube-dns",
            "kubectl logs -n kube-system -l k8s-app=kube-dns",
            "kubectl describe pod -n kube-system -l k8s-app=kube-dns",
        ])

    elif issue == "service_missing":
        recs.extend([
            "kube-dns service is missing",
            "kubectl get svc -n kube-system kube-dns",
            "Re-deploy CoreDNS if needed",
        ])

    elif issue == "config_error":
        recs.extend([
            "CoreDNS configuration error",
            "kubectl get cm -n kube-system coredns -o yaml",
            "Check Corefile syntax",
            "kubectl rollout restart deployment/coredns -n kube-system",
        ])

    elif issue == "upstream_dns":
        recs.extend([
            "Cannot reach upstream DNS",
            "Check /etc/resolv.conf on nodes",
            "Check network connectivity to upstream DNS",
            "Edit CoreDNS Corefile forward plugin",
        ])

    else:
        recs.extend([
            "kubectl get pods -n kube-system -l k8s-app=kube-dns",
            "kubectl logs -n kube-system -l k8s-app=kube-dns",
            "kubectl get cm coredns -n kube-system -o yaml",
        ])

    return recs


def main():
    """Run CoreDNS troubleshooter from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="CoreDNS troubleshooter")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    result = {
        "defaults": COREDNS_DEFAULTS,
        "debug_commands": [
            "kubectl get pods -n kube-system -l k8s-app=kube-dns",
            "kubectl get svc -n kube-system kube-dns",
            "kubectl get cm -n kube-system coredns -o yaml",
            "kubectl run test --rm -it --image=busybox -- nslookup kubernetes",
        ],
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("CoreDNS Troubleshooter")
        print(f"\nService: {COREDNS_DEFAULTS['service']} (IP: {COREDNS_DEFAULTS['default_ip']})")
        print(f"ConfigMap: {COREDNS_DEFAULTS['configmap']}")
        print("\nDebug commands:")
        for cmd in result["debug_commands"]:
            print(f"  $ {cmd}")

    sys.exit(0)


if __name__ == "__main__":
    main()
