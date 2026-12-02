#!/usr/bin/env python3
"""
API Server Health Checker for Kubernetes

Checks and diagnoses API server health endpoints:
- /livez - Is the process alive?
- /readyz - Is the server ready to serve?
- /healthz - Legacy combined endpoint

Sources (snippets):
- /readyz fails during: startup, etcd unavailable, watch cache init, shutdown
- /livez only checks if process is alive
- Failed /readyz with passing /livez is intentional during initialization
- Do not restart based on /readyz failures alone

Status: not run (needs cluster for real health checks)
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any


HEALTH_ENDPOINTS = {
    "livez": "/livez",
    "readyz": "/readyz",
    "healthz": "/healthz",
}


def get_health_endpoint(name: str) -> str:
    """Get health endpoint path."""
    return HEALTH_ENDPOINTS.get(name, f"/{name}")


def build_health_url(
    host: str = "localhost",
    port: int = 6443,
    endpoint: str = "livez",
    verbose: bool = False,
) -> str:
    """Build health check URL."""
    path = get_health_endpoint(endpoint)
    url = f"https://{host}:{port}{path}"
    if verbose:
        url += "?verbose"
    return url


def parse_health_response(status_code: int, body: str) -> dict[str, Any]:
    """Parse health check response."""
    result = {
        "status_code": status_code,
        "body": body,
        "failed_checks": [],
        "passed_checks": [],
    }

    if status_code == 200:
        result["status"] = "healthy"
    else:
        result["status"] = "unhealthy"

    # Parse verbose output format: [+]name ok or [-]name failed
    for line in body.split("\n"):
        line = line.strip()
        if line.startswith("[+]"):
            check_name = line[3:].split()[0]
            result["passed_checks"].append(check_name)
        elif line.startswith("[-]"):
            check_name = line[3:].split()[0]
            result["failed_checks"].append(check_name)

    return result


def diagnose_health_failure(health_result: dict[str, Any]) -> dict[str, Any]:
    """Diagnose health check failure."""
    failed = health_result.get("failed_checks", [])

    # Check for specific failures
    for check in failed:
        check_lower = check.lower()
        if "etcd" in check_lower:
            return {
                "issue": "etcd_unavailable",
                "detail": "etcd is not reachable or unhealthy",
                "check": check,
            }
        if "informer" in check_lower or "sync" in check_lower:
            return {
                "issue": "watch_cache_initializing",
                "detail": "Watch cache is still initializing",
                "check": check,
            }
        if "shutdown" in check_lower:
            return {
                "issue": "graceful_shutdown",
                "detail": "API server is shutting down gracefully",
                "check": check,
            }
        if "poststarthook" in check_lower:
            return {
                "issue": "startup_hooks",
                "detail": "Post-start hooks not completed",
                "check": check,
            }

    # Generic failure
    return {
        "issue": "unknown",
        "detail": "Unknown health check failure",
        "failed_checks": failed,
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "etcd_unavailable":
        recs.extend([
            "etcd is not reachable",
            "Check etcd health: etcdctl endpoint health",
            "Check etcd service: systemctl status etcd",
            "Check etcd connectivity from API server",
            "kubectl get --raw /readyz?verbose | grep etcd",
        ])

    elif issue == "watch_cache_initializing":
        recs.extend([
            "Watch cache is still initializing (normal during startup)",
            "Wait for initialization to complete",
            "Check if etcd is under heavy load",
            "This is NOT a reason to restart the API server",
        ])

    elif issue == "graceful_shutdown":
        recs.extend([
            "API server is shutting down gracefully",
            "This is intentional, do not interfere",
            "Traffic should be routed to other replicas",
        ])

    elif issue == "startup_hooks":
        recs.extend([
            "Post-start hooks not completed",
            "Wait for startup to complete",
            "Check API server logs for hook errors",
        ])

    else:
        recs.extend([
            "kubectl get --raw /livez?verbose",
            "kubectl get --raw /readyz?verbose",
            "Check API server logs: journalctl -u kube-apiserver",
        ])

    return recs


def analyze_health(livez_ok: bool, readyz_ok: bool) -> dict[str, Any]:
    """Analyze combined health status."""
    if livez_ok and readyz_ok:
        return {
            "overall": "healthy",
            "detail": "API server is healthy and ready",
        }
    elif livez_ok and not readyz_ok:
        return {
            "overall": "initializing",
            "detail": "API server alive but not ready (normal during startup)",
            "action": "Wait for readiness, do NOT restart",
        }
    elif not livez_ok:
        return {
            "overall": "dead",
            "detail": "API server process is not responding",
            "action": "Investigate process, may need restart",
        }
    return {
        "overall": "unknown",
    }


def main():
    """Run API server health checker from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="API server health checker")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--endpoint", type=str, default="livez",
                        choices=["livez", "readyz", "healthz"],
                        help="Health endpoint to check")
    parser.add_argument("--verbose", action="store_true", help="Include verbose checks")
    args = parser.parse_args()

    # Demo analysis
    result = {
        "endpoint": get_health_endpoint(args.endpoint),
        "url": build_health_url(endpoint=args.endpoint, verbose=args.verbose),
        "demo_status": "healthy",
        "recommendations": [
            "kubectl get --raw /livez?verbose",
            "kubectl get --raw /readyz?verbose",
            "curl -k https://localhost:6443/healthz",
        ],
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Endpoint: {result['endpoint']}")
        print(f"URL: {result['url']}")
        print(f"Status: {result['demo_status']} (demo)")
        print("Check commands:")
        for cmd in result["recommendations"]:
            print(f"  $ {cmd}")

    sys.exit(0)


if __name__ == "__main__":
    main()
