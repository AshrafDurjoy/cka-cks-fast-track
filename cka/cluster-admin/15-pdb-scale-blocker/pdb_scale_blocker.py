#!/usr/bin/env python3
"""
PDB Scale-Down Blocker Detector

Identifies PodDisruptionBudgets blocking Cluster Autoscaler scale-down.

The Cluster Autoscaler cannot remove a node if evicting its pods would
violate a PDB. This tool finds:
1. PDBs with zero disruptions allowed (blocking all scale-down)
2. Which PDBs block eviction from specific nodes
3. Recommendations to unblock while maintaining availability

Sources (snippets, not opened):
- PDBs limit voluntary disruptions during node drains and upgrades
- Zero disruptions allowed blocks Cluster Autoscaler entirely
- Scale up workload or adjust PDB to allow at least one disruption

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None


def parse_int_or_percent(value: int | str, total: int, round_up: bool = True) -> int:
    """
    Parse an integer or percentage string.

    Args:
        value: Integer or percentage string like "50%"
        total: Total count for percentage calculation
        round_up: If True, ceil the result; if False, floor it

    Returns:
        Integer value
    """
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.endswith("%"):
        percent = int(value[:-1]) / 100.0
        if round_up:
            return math.ceil(total * percent)
        return math.floor(total * percent)
    return int(value)


def selector_matches(selector: dict[str, Any], labels: dict[str, str]) -> bool:
    """
    Check if a PDB selector matches pod labels.

    Args:
        selector: PDB selector with matchLabels
        labels: Pod labels

    Returns:
        True if selector matches labels
    """
    match_labels = selector.get("matchLabels", {})
    if not match_labels:
        return True  # Empty selector matches everything
    for key, value in match_labels.items():
        if labels.get(key) != value:
            return False
    return True


def parse_pdb_status(pdb: dict[str, Any]) -> dict[str, Any]:
    """
    Parse a PDB and determine if it's blocking scale-down.

    Args:
        pdb: PodDisruptionBudget resource

    Returns:
        Dict with blocking status, allowed count, reason
    """
    metadata = pdb.get("metadata", {})
    status = pdb.get("status", {})
    spec = pdb.get("spec", {})

    name = metadata.get("name", "unknown")
    namespace = metadata.get("namespace", "default")

    allowed = status.get("disruptionsAllowed", 0)
    current_healthy = status.get("currentHealthy", 0)
    desired_healthy = status.get("desiredHealthy", 0)
    expected_pods = status.get("expectedPods", 0)

    result = {
        "name": name,
        "namespace": namespace,
        "allowed": allowed,
        "current_healthy": current_healthy,
        "desired_healthy": desired_healthy,
        "expected_pods": expected_pods,
        "blocking": False,
        "reason": "",
    }

    # Check if blocking
    if allowed == 0:
        result["blocking"] = True
        if current_healthy < desired_healthy:
            result["reason"] = f"Unhealthy: {current_healthy}/{desired_healthy} healthy pods"
        elif expected_pods <= desired_healthy:
            result["reason"] = f"At minimum: {expected_pods} pods, {desired_healthy} required healthy"
        else:
            result["reason"] = "Zero disruptions allowed"

    return result


def identify_blocking_pdbs(pdbs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Identify all PDBs blocking scale-down.

    Args:
        pdbs: List of PodDisruptionBudget resources

    Returns:
        List of blocking PDB info
    """
    blockers = []
    for pdb in pdbs:
        status = parse_pdb_status(pdb)
        if status["blocking"]:
            blockers.append(status)
    return blockers


def calculate_slack(pdb: dict[str, Any]) -> int:
    """
    Calculate how many more pods are available than required.

    Args:
        pdb: PodDisruptionBudget resource

    Returns:
        Number of pods above the minimum requirement
    """
    spec = pdb.get("spec", {})
    status = pdb.get("status", {})

    current_healthy = status.get("currentHealthy", 0)
    expected_pods = status.get("expectedPods", current_healthy)

    if "minAvailable" in spec:
        min_avail = parse_int_or_percent(spec["minAvailable"], expected_pods, round_up=True)
        return current_healthy - min_avail
    elif "maxUnavailable" in spec:
        max_unavail = parse_int_or_percent(spec["maxUnavailable"], expected_pods, round_up=False)
        return min(max_unavail, current_healthy)

    return 0


def recommend_fix(pdb: dict[str, Any]) -> str:
    """
    Recommend how to fix a blocking PDB.

    Args:
        pdb: PodDisruptionBudget resource

    Returns:
        Recommendation string
    """
    spec = pdb.get("spec", {})
    status = pdb.get("status", {})

    current_healthy = status.get("currentHealthy", 0)
    expected_pods = status.get("expectedPods", 0)

    if "minAvailable" in spec:
        min_avail = spec["minAvailable"]
        if isinstance(min_avail, int):
            if expected_pods <= min_avail:
                return f"Scale workload to at least {min_avail + 1} replicas (currently {expected_pods})"
            return f"Pods are unhealthy. Check pod status and fix issues"
        else:
            return "Scale up replicas or reduce minAvailable percentage"

    if "maxUnavailable" in spec:
        max_unavail = spec["maxUnavailable"]
        if max_unavail == 0 or max_unavail == "0%":
            return "Set maxUnavailable to at least 1 or 10%"
        return "Pods are unhealthy. Check pod status and fix issues"

    return "Check PDB configuration and pod health"


def check_pdbs(pdbs: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Check all PDBs and return a summary.

    Args:
        pdbs: List of PodDisruptionBudget resources

    Returns:
        Summary with total, blocking count, and blocker details
    """
    blockers = identify_blocking_pdbs(pdbs)

    for blocker in blockers:
        # Find the original PDB for recommendations
        for pdb in pdbs:
            meta = pdb.get("metadata", {})
            if meta.get("name") == blocker["name"] and meta.get("namespace") == blocker["namespace"]:
                blocker["recommendation"] = recommend_fix(pdb)
                blocker["slack"] = calculate_slack(pdb)
                break

    return {
        "total": len(pdbs),
        "blocking_count": len(blockers),
        "blockers": blockers,
    }


def find_node_blockers(
    node_name: str,
    pods: list[dict[str, Any]],
    pdbs: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Find which PDBs would block eviction from a specific node.

    Args:
        node_name: Name of the node to check
        pods: List of Pod resources
        pdbs: List of PodDisruptionBudget resources

    Returns:
        List of blocking PDBs for this node
    """
    # Find pods on this node
    node_pods = []
    for pod in pods:
        spec = pod.get("spec", {})
        if spec.get("nodeName") == node_name:
            node_pods.append(pod)

    # Check which PDBs select these pods and are blocking
    blockers = []
    for pdb in pdbs:
        pdb_meta = pdb.get("metadata", {})
        pdb_spec = pdb.get("spec", {})
        pdb_status = pdb.get("status", {})

        selector = pdb_spec.get("selector", {})
        pdb_namespace = pdb_meta.get("namespace", "default")

        # Check if any pod on this node is selected by this PDB
        for pod in node_pods:
            pod_meta = pod.get("metadata", {})
            if pod_meta.get("namespace") != pdb_namespace:
                continue

            pod_labels = pod_meta.get("labels", {})
            if selector_matches(selector, pod_labels):
                # This PDB selects a pod on this node
                allowed = pdb_status.get("disruptionsAllowed", 0)
                if allowed == 0:
                    blockers.append({
                        "pdb_name": pdb_meta.get("name"),
                        "pdb_namespace": pdb_namespace,
                        "pod_name": pod_meta.get("name"),
                        "reason": "Zero disruptions allowed",
                    })
                break

    return blockers


def main():
    """Run PDB blocker detection from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Detect PDBs blocking scale-down")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--node", help="Check blockers for a specific node")
    parser.add_argument("files", nargs="*", help="PDB YAML files (or read from stdin)")
    args = parser.parse_args()

    # Read PDBs from files or stdin
    pdbs = []
    if args.files:
        for f in args.files:
            path = Path(f)
            if path.exists():
                content = path.read_text()
                if yaml:
                    for doc in yaml.safe_load_all(content):
                        if doc and doc.get("kind") == "PodDisruptionBudget":
                            pdbs.append(doc)
    else:
        # Read from stdin
        content = sys.stdin.read()
        try:
            data = json.loads(content)
            if "items" in data:
                pdbs = data["items"]
            else:
                pdbs = [data]
        except json.JSONDecodeError:
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc and doc.get("kind") == "PodDisruptionBudget":
                        pdbs.append(doc)

    if not pdbs:
        print("No PDBs found")
        sys.exit(0)

    summary = check_pdbs(pdbs)

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Total PDBs: {summary['total']}")
        print(f"Blocking: {summary['blocking_count']}")
        print()
        if summary["blockers"]:
            print("Blocking PDBs:")
            for b in summary["blockers"]:
                print(f"  {b['namespace']}/{b['name']}")
                print(f"    Reason: {b['reason']}")
                print(f"    Healthy: {b['current_healthy']}/{b['expected_pods']}")
                if "recommendation" in b:
                    print(f"    Fix: {b['recommendation']}")
                print()

    sys.exit(1 if summary["blocking_count"] > 0 else 0)


if __name__ == "__main__":
    main()
