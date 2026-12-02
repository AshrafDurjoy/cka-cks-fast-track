#!/usr/bin/env python3
"""
Node Conditions Analyzer for Kubernetes

Analyzes node conditions:
- Ready (True=healthy, False=critical)
- MemoryPressure (True=warning)
- DiskPressure (True=warning)
- PIDPressure (True=warning)
- NetworkUnavailable (True=critical)

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import sys
from typing import Any


CONDITION_HEALTH = {
    "Ready": {"True": "healthy", "False": "critical", "Unknown": "warning"},
    "MemoryPressure": {"True": "warning", "False": "healthy"},
    "DiskPressure": {"True": "warning", "False": "healthy"},
    "PIDPressure": {"True": "warning", "False": "healthy"},
    "NetworkUnavailable": {"True": "critical", "False": "healthy"},
}


def analyze_condition(condition: dict[str, Any]) -> dict[str, Any]:
    """Analyze a single node condition."""
    ctype = condition.get("type", "Unknown")
    status = condition.get("status", "Unknown")

    health_map = CONDITION_HEALTH.get(ctype, {})
    health = health_map.get(status, "unknown")

    return {
        "type": ctype,
        "status": status,
        "health": health,
        "message": condition.get("message", ""),
    }


def diagnose_node_conditions(conditions: list[dict[str, Any]]) -> dict[str, Any]:
    """Diagnose node from its conditions."""
    for cond in conditions:
        ctype = cond.get("type", "")
        status = cond.get("status", "")

        if ctype == "Ready" and status != "True":
            return {
                "issue": "not_ready",
                "detail": f"Node Ready={status}",
            }

        if ctype == "MemoryPressure" and status == "True":
            return {
                "issue": "memory_pressure",
                "detail": "Node under memory pressure",
            }

        if ctype == "DiskPressure" and status == "True":
            return {
                "issue": "disk_pressure",
                "detail": "Node under disk pressure",
            }

        if ctype == "PIDPressure" and status == "True":
            return {
                "issue": "pid_pressure",
                "detail": "Node under PID pressure",
            }

        if ctype == "NetworkUnavailable" and status == "True":
            return {
                "issue": "network_unavailable",
                "detail": "Node network is unavailable",
            }

    return {"issue": "healthy", "detail": "All conditions normal"}


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "not_ready":
        recs.extend([
            "Node is NotReady",
            "Check kubelet: systemctl status kubelet",
            "Check kubelet logs: journalctl -u kubelet",
            "Check container runtime: crictl info",
        ])

    elif issue == "memory_pressure":
        recs.extend([
            "Node under memory pressure (may evict pods)",
            "Check memory: free -h",
            "Check pod memory usage: kubectl top pods -A",
            "Consider adding more nodes or reducing workloads",
        ])

    elif issue == "disk_pressure":
        recs.extend([
            "Node under disk pressure (may evict pods)",
            "Check disk: df -h",
            "Clean up: crictl rmi --prune",
            "Check container logs: du -sh /var/log/",
        ])

    elif issue == "pid_pressure":
        recs.extend([
            "Node under PID pressure",
            "Check processes: ps aux | wc -l",
            "Look for fork bombs or runaway processes",
        ])

    elif issue == "network_unavailable":
        recs.extend([
            "Node network is unavailable",
            "Check CNI: ls /etc/cni/net.d/",
            "Check CNI pods: kubectl get pods -n kube-system -l app=calico-node",
            "Restart CNI daemonset if needed",
        ])

    return recs


def main():
    """Run node conditions analyzer from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Node conditions analyzer")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    # Demo
    sample = [
        {"type": "Ready", "status": "True"},
        {"type": "MemoryPressure", "status": "False"},
        {"type": "DiskPressure", "status": "False"},
    ]
    
    result = {
        "conditions": [analyze_condition(c) for c in sample],
        "diagnosis": diagnose_node_conditions(sample),
        "debug_commands": [
            "kubectl describe node <node>",
            "kubectl get nodes -o wide",
        ],
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Node Conditions (demo):")
        for c in result["conditions"]:
            print(f"  {c['type']}: {c['status']} ({c['health']})")
        print(f"\nDiagnosis: {result['diagnosis']['issue']}")

    sys.exit(0)


if __name__ == "__main__":
    main()
