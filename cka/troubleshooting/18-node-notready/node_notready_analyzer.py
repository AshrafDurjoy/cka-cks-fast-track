#!/usr/bin/env python3
"""
Node NotReady Analyzer

Diagnoses why Kubernetes nodes are in NotReady state:
- Kubelet stopped/crashed
- Memory pressure
- Disk pressure
- PID pressure
- CNI not ready
- Network issues to API server

Sources (snippets, not opened):
- Node conditions: Ready, MemoryPressure, DiskPressure, PIDPressure
- Kubelet heartbeat via Lease object (node-controller-manager)
- Taints added automatically: node.kubernetes.io/not-ready

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None


PROBLEM_TAINTS = [
    "node.kubernetes.io/not-ready",
    "node.kubernetes.io/unschedulable",
    "node.kubernetes.io/unreachable",
    "node.kubernetes.io/memory-pressure",
    "node.kubernetes.io/disk-pressure",
    "node.kubernetes.io/pid-pressure",
    "node.kubernetes.io/network-unavailable",
]


def is_node_ready(node: dict[str, Any]) -> bool:
    """Check if node is in Ready state."""
    conditions = node.get("status", {}).get("conditions", [])

    for cond in conditions:
        if cond.get("type") == "Ready":
            return cond.get("status") == "True"

    return False


def get_ready_condition(node: dict[str, Any]) -> dict[str, Any] | None:
    """Get the Ready condition from node."""
    conditions = node.get("status", {}).get("conditions", [])

    for cond in conditions:
        if cond.get("type") == "Ready":
            return cond

    return None


def get_pressure_conditions(node: dict[str, Any]) -> list[dict[str, Any]]:
    """Get all pressure conditions that are True."""
    conditions = node.get("status", {}).get("conditions", [])
    pressure_types = ["MemoryPressure", "DiskPressure", "PIDPressure"]

    return [c for c in conditions if c.get("type") in pressure_types and c.get("status") == "True"]


def get_problem_taints(node: dict[str, Any]) -> list[dict[str, Any]]:
    """Get taints that indicate node problems."""
    taints = node.get("spec", {}).get("taints", [])

    return [t for t in taints if t.get("key") in PROBLEM_TAINTS]


def diagnose_node(node: dict[str, Any]) -> dict[str, Any]:
    """Diagnose why node is NotReady."""
    name = node.get("metadata", {}).get("name", "unknown")
    ready_cond = get_ready_condition(node)

    # Check if actually ready
    if is_node_ready(node):
        return {
            "node": name,
            "issue": "none",
            "detail": "Node is Ready",
        }

    # Check for kubelet stopped (Unknown status)
    if ready_cond and ready_cond.get("status") == "Unknown":
        return {
            "node": name,
            "issue": "kubelet_stopped",
            "detail": "Kubelet stopped posting status",
            "message": ready_cond.get("message", ""),
        }

    # Check for CNI not ready
    if ready_cond:
        message = ready_cond.get("message", "")
        if "NetworkPluginNotReady" in message or "network not ready" in message.lower():
            return {
                "node": name,
                "issue": "cni_not_ready",
                "detail": "CNI plugin not initialized",
                "message": message,
            }

    # Check for resource pressure
    pressure = get_pressure_conditions(node)
    if pressure:
        types = [p.get("type") for p in pressure]
        return {
            "node": name,
            "issue": "resource_pressure",
            "detail": ", ".join(types),
            "pressure_conditions": pressure,
        }

    # Check ready condition reason
    if ready_cond:
        reason = ready_cond.get("reason", "")
        message = ready_cond.get("message", "")

        if "container runtime" in message.lower():
            return {
                "node": name,
                "issue": "container_runtime",
                "detail": "Container runtime issue",
                "message": message,
            }

        return {
            "node": name,
            "issue": "kubelet_not_ready",
            "detail": f"Kubelet reports: {reason}",
            "message": message,
        }

    return {
        "node": name,
        "issue": "unknown",
        "detail": "Could not determine cause",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get fix recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")
    detail = diagnosis.get("detail", "")

    if issue == "kubelet_stopped":
        recs.extend([
            "SSH to node and check kubelet: systemctl status kubelet",
            "Check kubelet logs: journalctl -u kubelet -n 100",
            "Restart kubelet: systemctl restart kubelet",
            "Check if node has network connectivity to API server",
        ])

    elif issue == "resource_pressure":
        if "MemoryPressure" in detail:
            recs.extend([
                "Check memory usage: free -h",
                "Find memory-heavy processes: ps aux --sort=-%mem | head",
                "Consider evicting pods or adding memory",
                "Check kubelet eviction thresholds",
            ])
        if "DiskPressure" in detail:
            recs.extend([
                "Check disk usage: df -h",
                "Clean up container images: crictl rmi --prune",
                "Clean up old logs: journalctl --vacuum-time=1d",
                "Check /var/lib/kubelet and /var/lib/containerd",
            ])
        if "PIDPressure" in detail:
            recs.extend([
                "Check PID count: cat /proc/sys/kernel/pid_max",
                "Find PID-heavy processes: ps aux | wc -l",
                "Consider increasing pid_max or reducing pods",
            ])

    elif issue == "cni_not_ready":
        recs.extend([
            "Check CNI pods: kubectl get pods -n kube-system | grep -E 'calico|flannel|weave|cilium'",
            "Check CNI plugin logs: kubectl logs -n kube-system <cni-pod>",
            "Verify CNI config: ls /etc/cni/net.d/",
            "Reinstall CNI if needed",
        ])

    elif issue == "container_runtime":
        recs.extend([
            "Check container runtime: systemctl status containerd",
            "Check runtime logs: journalctl -u containerd -n 100",
            "Restart runtime: systemctl restart containerd",
        ])

    elif issue == "kubelet_not_ready":
        recs.extend([
            "Check kubelet status: systemctl status kubelet",
            "Check kubelet logs: journalctl -u kubelet -n 100",
            "Check kubelet config: cat /var/lib/kubelet/config.yaml",
            "Check certificates: ls -la /var/lib/kubelet/pki/",
        ])

    else:
        recs.extend([
            "kubectl describe node <name>",
            "kubectl get events --field-selector involvedObject.name=<node>",
            "SSH to node and check system logs",
        ])

    return recs


def analyze_node(node: dict[str, Any]) -> dict[str, Any]:
    """Analyze a node and return complete diagnosis."""
    diagnosis = diagnose_node(node)
    diagnosis["recommendations"] = get_recommendations(diagnosis)
    diagnosis["taints"] = get_problem_taints(node)
    return diagnosis


def main():
    """Run node analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Troubleshoot NotReady nodes")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("files", nargs="*", help="YAML files with node definitions")
    args = parser.parse_args()

    nodes = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc and doc.get("kind") == "Node":
                        nodes.append(doc)

    if not nodes:
        print("No nodes found")
        sys.exit(0)

    results = []
    for node in nodes:
        diagnosis = analyze_node(node)
        results.append(diagnosis)

    if args.json:
        print(json.dumps({"diagnoses": results}, indent=2))
    else:
        for diag in results:
            print(f"Node: {diag['node']}")
            print(f"  Issue: {diag['issue']}")
            print(f"  Detail: {diag.get('detail', 'N/A')}")
            if diag.get("taints"):
                print(f"  Problem Taints: {len(diag['taints'])}")
            print("  Recommendations:")
            for rec in diag["recommendations"]:
                print(f"    - {rec}")
            print()

    sys.exit(0)


if __name__ == "__main__":
    main()
