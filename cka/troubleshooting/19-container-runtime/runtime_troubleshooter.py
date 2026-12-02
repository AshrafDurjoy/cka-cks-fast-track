#!/usr/bin/env python3
"""
Container Runtime Troubleshooter for Kubernetes

Diagnoses CRI/containerd/CRI-O issues:
- CRI v1 API not implemented
- Socket connectivity
- Sandbox creation failures
- CNI plugin issues

Sources (snippets):
- containerd is the default runtime since K8s 1.24
- crictl is the CLI tool for CRI runtimes
- CRI v1 error means old containerd or disabled plugin
- CNI is managed by CRI runtime, not kubelet

Status: not run (needs cluster for real runtime checks)
"""

from __future__ import annotations

import json
import sys
from typing import Any


RUNTIME_SOCKETS = {
    "containerd": "/run/containerd/containerd.sock",
    "cri-o": "/var/run/crio/crio.sock",
    "docker": "/var/run/docker.sock",
}


CRICTL_COMMANDS = {
    "ps": "crictl ps",
    "pods": "crictl pods",
    "images": "crictl images",
    "logs": "crictl logs",
    "inspect": "crictl inspect",
    "info": "crictl info",
    "stats": "crictl stats",
}


def detect_runtime(socket_path: str) -> dict[str, Any]:
    """Detect container runtime from socket path."""
    if "containerd" in socket_path:
        return {
            "runtime": "containerd",
            "socket": socket_path,
            "service": "containerd.service",
        }
    elif "crio" in socket_path:
        return {
            "runtime": "cri-o",
            "socket": socket_path,
            "service": "crio.service",
        }
    elif "docker" in socket_path:
        return {
            "runtime": "docker",
            "socket": socket_path,
            "service": "docker.service",
        }
    return {
        "runtime": "unknown",
        "socket": socket_path,
    }


def get_socket_path(runtime: str) -> str:
    """Get default socket path for a runtime."""
    return RUNTIME_SOCKETS.get(runtime, "/run/containerd/containerd.sock")


def get_crictl_command(cmd: str, arg: str = "") -> str:
    """Get crictl command."""
    base = CRICTL_COMMANDS.get(cmd, f"crictl {cmd}")
    if arg:
        return f"{base} {arg}"
    return base


def diagnose_runtime_error(error_message: str) -> dict[str, Any]:
    """Diagnose runtime error from error message."""
    error_lower = error_message.lower()

    if "cri v1" in error_lower or "not implemented" in error_lower:
        return {
            "issue": "cri_version",
            "detail": "CRI v1 API not implemented (old containerd or disabled plugin)",
        }

    if "cannot connect" in error_lower or "connection refused" in error_lower:
        return {
            "issue": "socket_unavailable",
            "detail": "Cannot connect to container runtime socket",
        }

    if "sandbox" in error_lower:
        return {
            "issue": "sandbox_failure",
            "detail": "Failed to create pod sandbox",
        }

    if "cni" in error_lower:
        return {
            "issue": "cni_error",
            "detail": "CNI plugin not initialized or failed",
        }

    if "image" in error_lower and "pull" in error_lower:
        return {
            "issue": "image_pull",
            "detail": "Failed to pull container image",
        }

    if "timeout" in error_lower:
        return {
            "issue": "timeout",
            "detail": "Operation timed out",
        }

    return {
        "issue": "unknown",
        "detail": "Unknown runtime error",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "cri_version":
        recs.extend([
            "CRI v1 API not implemented",
            "Fix 1: Update containerd to >= 1.6",
            "Fix 2: Enable CRI plugin in /etc/containerd/config.toml",
            "  Remove 'disabled_plugins = [\"cri\"]' if present",
            "Fix 3: Restart containerd: systemctl restart containerd",
        ])

    elif issue == "socket_unavailable":
        recs.extend([
            "Container runtime socket not responding",
            "Check service: systemctl status containerd",
            "Start service: systemctl start containerd",
            "Check socket: ls -la /run/containerd/containerd.sock",
            "Check logs: journalctl -u containerd -n 50",
        ])

    elif issue == "sandbox_failure":
        recs.extend([
            "Pod sandbox creation failed",
            "Check CNI: crictl info | grep -A5 cni",
            "Check CNI config: ls /etc/cni/net.d/",
            "Check CNI binaries: ls /opt/cni/bin/",
            "Restart runtime: systemctl restart containerd",
        ])

    elif issue == "cni_error":
        recs.extend([
            "CNI plugin error",
            "Check CNI config exists: ls /etc/cni/net.d/",
            "Check CNI binaries exist: ls /opt/cni/bin/",
            "CNI is managed by the CRI runtime (not kubelet since 1.24)",
            "Reinstall CNI plugin if missing",
        ])

    else:
        recs.extend([
            "crictl ps                  # List running containers",
            "crictl pods                # List pods",
            "crictl info                # Runtime info",
            "journalctl -u containerd   # Runtime logs",
        ])

    return recs


def analyze_runtime(runtime: str = "containerd") -> dict[str, Any]:
    """Full runtime analysis."""
    info = detect_runtime(get_socket_path(runtime))
    info["debug_commands"] = [
        f"systemctl status {info.get('service', 'containerd.service')}",
        "crictl info",
        "crictl pods",
        "crictl ps -a",
    ]
    return info


def main():
    """Run runtime troubleshooter from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Container runtime troubleshooter")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--error", type=str, help="Diagnose error message")
    parser.add_argument("--runtime", type=str, default="containerd",
                        help="Runtime name (containerd, cri-o)")
    args = parser.parse_args()

    if args.error:
        diag = diagnose_runtime_error(args.error)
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

    # Runtime analysis
    result = analyze_runtime(args.runtime)
    result["recommendations"] = [
        "Runtime analysis (demo data)",
        f"Socket: {result.get('socket', 'N/A')}",
    ]

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Runtime: {result['runtime']}")
        print(f"Socket: {result['socket']}")
        print(f"Service: {result.get('service', 'N/A')}")
        print("Debug commands:")
        for cmd in result.get("debug_commands", []):
            print(f"  $ {cmd}")

    sys.exit(0)


if __name__ == "__main__":
    main()
