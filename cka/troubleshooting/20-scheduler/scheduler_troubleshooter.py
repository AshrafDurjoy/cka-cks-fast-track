#!/usr/bin/env python3
"""
Scheduler Troubleshooter for Kubernetes

Diagnoses FailedScheduling and Pending pod issues:
- Insufficient resources (CPU, memory)
- Taint/toleration mismatches
- Node affinity/selector issues
- PVC binding failures

Sources (snippets):
- FailedScheduling means scheduler cannot find suitable node
- "0/N nodes available" means ALL constraints failed
- First reason in message is not necessarily the only problem
- Check all reasons before scaling nodes

Status: not run (needs cluster for real scheduling tests)
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any


REASON_CATEGORIES = {
    "cpu": "resources",
    "memory": "resources",
    "ephemeral-storage": "resources",
    "pods": "resources",
    "taint": "taints",
    "affinity": "affinity",
    "selector": "affinity",
    "volume": "volumes",
    "pvc": "volumes",
    "unschedulable": "node_condition",
    "cordoned": "node_condition",
}


def parse_scheduling_event(message: str) -> dict[str, Any]:
    """Parse a FailedScheduling event message."""
    result = {
        "total_nodes": 0,
        "available_nodes": 0,
        "reasons": [],
        "raw": message,
    }

    # Parse "0/N nodes are available" pattern
    match = re.search(r"(\d+)/(\d+)\s+nodes?\s+(?:is|are)\s+available", message)
    if match:
        result["available_nodes"] = int(match.group(1))
        result["total_nodes"] = int(match.group(2))

    # Extract reasons
    message_lower = message.lower()
    if "insufficient cpu" in message_lower:
        result["reasons"].append("cpu")
    if "insufficient memory" in message_lower:
        result["reasons"].append("memory")
    if "insufficient ephemeral-storage" in message_lower:
        result["reasons"].append("ephemeral-storage")
    if "taint" in message_lower:
        result["reasons"].append("taints")
    if "affinity" in message_lower or "selector" in message_lower:
        result["reasons"].append("affinity")
    if "volume" in message_lower or "pvc" in message_lower:
        result["reasons"].append("volume")
    if "unschedulable" in message_lower:
        result["reasons"].append("unschedulable")

    return result


def classify_scheduling_reason(reason: str) -> str:
    """Classify a scheduling reason into categories."""
    reason_lower = reason.lower()
    for keyword, category in REASON_CATEGORIES.items():
        if keyword in reason_lower:
            return category
    return "unknown"


def diagnose_scheduling_failure(parsed: dict[str, Any]) -> dict[str, Any]:
    """Diagnose scheduling failure from parsed event."""
    reasons = parsed.get("reasons", [])

    # Check for specific issues
    if "cpu" in reasons or "memory" in reasons or "ephemeral-storage" in reasons:
        return {
            "issue": "insufficient_resources",
            "detail": "Node(s) do not have enough resources",
            "reasons": reasons,
        }

    if "taints" in reasons:
        return {
            "issue": "taint_mismatch",
            "detail": "Pod doesn't tolerate node taints",
            "reasons": reasons,
        }

    if "affinity" in reasons:
        return {
            "issue": "affinity_mismatch",
            "detail": "No node matches pod's affinity/selector",
            "reasons": reasons,
        }

    if "volume" in reasons:
        return {
            "issue": "volume_binding",
            "detail": "PVC cannot be bound on available nodes",
            "reasons": reasons,
        }

    if "unschedulable" in reasons:
        return {
            "issue": "node_unschedulable",
            "detail": "Node(s) are cordoned or unschedulable",
            "reasons": reasons,
        }

    return {
        "issue": "unknown",
        "detail": "Could not determine scheduling failure cause",
        "reasons": reasons,
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "insufficient_resources":
        recs.extend([
            "Nodes do not have enough resources for the pod",
            "Options:",
            "  1. Reduce pod resource requests",
            "  2. Add more nodes to the cluster",
            "  3. Remove/evict other workloads",
            "Check: kubectl describe nodes | grep -A5 Allocatable",
        ])

    elif issue == "taint_mismatch":
        recs.extend([
            "Pod doesn't tolerate node taints",
            "Check node taints: kubectl describe nodes | grep Taints",
            "Add toleration to pod spec, or",
            "Remove taint: kubectl taint nodes <node> <key>-",
        ])

    elif issue == "affinity_mismatch":
        recs.extend([
            "No node matches pod's nodeSelector or affinity",
            "Check pod spec: kubectl get pod <pod> -o yaml | grep -A10 nodeSelector",
            "Check node labels: kubectl get nodes --show-labels",
            "Either relax affinity rules or label nodes appropriately",
        ])

    elif issue == "volume_binding":
        recs.extend([
            "PVC cannot be bound to a PV on available nodes",
            "Check PVC status: kubectl get pvc",
            "Check PV node affinity: kubectl get pv -o yaml",
            "PV may be tied to a specific zone/node",
        ])

    elif issue == "node_unschedulable":
        recs.extend([
            "Node(s) are cordoned or marked unschedulable",
            "Check: kubectl get nodes",
            "Uncordon: kubectl uncordon <node>",
        ])

    else:
        recs.extend([
            "kubectl describe pod <pod> | grep -A5 Events",
            "kubectl describe nodes | grep -A5 Taints",
            "kubectl get events --field-selector reason=FailedScheduling",
        ])

    return recs


def analyze_scheduling(event_message: str) -> dict[str, Any]:
    """Full scheduling analysis."""
    parsed = parse_scheduling_event(event_message)
    diagnosis = diagnose_scheduling_failure(parsed)
    diagnosis["total_nodes"] = parsed["total_nodes"]
    diagnosis["available_nodes"] = parsed["available_nodes"]
    diagnosis["recommendations"] = get_recommendations(diagnosis)
    return diagnosis


def main():
    """Run scheduler troubleshooter from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Scheduler troubleshooter")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--message", type=str, help="FailedScheduling event message")
    args = parser.parse_args()

    if args.message:
        result = analyze_scheduling(args.message)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"Issue: {result['issue']}")
            print(f"Detail: {result['detail']}")
            print(f"Nodes: {result['available_nodes']}/{result['total_nodes']} available")
            print("Recommendations:")
            for rec in result.get("recommendations", []):
                print(f"  {rec}")
        sys.exit(0)

    # Demo
    sample = "0/3 nodes are available: 1 Insufficient cpu, 2 node(s) had taints"
    result = analyze_scheduling(sample)
    result["demo"] = True

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Demo analysis:")
        print(f"Message: {sample}")
        print(f"Issue: {result['issue']}")
        print(f"Nodes: {result['available_nodes']}/{result['total_nodes']} available")

    sys.exit(0)


if __name__ == "__main__":
    main()
