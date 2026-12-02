#!/usr/bin/env python3
"""
Pod Pending State Analyzer

Diagnoses why pods are stuck in Pending state:
- Insufficient resources (CPU, memory, GPU)
- Node selector mismatch
- Taints without tolerations
- PVC binding issues
- Affinity/anti-affinity conflicts

Sources (snippets, not opened):
- Pods stuck in Pending means scheduler cannot find suitable node
- Common causes: resources, node constraints, PVC, taints
- Unlike CrashLoopBackOff, pod never starts at all

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None


def parse_resource(value: str | int | float, resource_type: str) -> float:
    """Parse a Kubernetes resource value."""
    if isinstance(value, (int, float)):
        return float(value)

    value = str(value)

    if resource_type == "cpu":
        if value.endswith("m"):
            return float(value[:-1]) / 1000.0
        return float(value)

    # Memory
    multipliers = {
        "Ki": 1024,
        "Mi": 1024**2,
        "Gi": 1024**3,
        "Ti": 1024**4,
        "K": 1000,
        "M": 1000**2,
        "G": 1000**3,
        "T": 1000**4,
    }

    for suffix, mult in multipliers.items():
        if value.endswith(suffix):
            return float(value[: -len(suffix)]) * mult

    return float(value)


def parse_pod_spec(pod: dict[str, Any]) -> dict[str, Any]:
    """Parse pod into simplified structure."""
    metadata = pod.get("metadata", {})
    spec = pod.get("spec", {})
    status = pod.get("status", {})

    # Sum resource requests across containers
    total_cpu = 0.0
    total_memory = 0.0

    for container in spec.get("containers", []):
        resources = container.get("resources", {})
        requests = resources.get("requests", {})
        if "cpu" in requests:
            total_cpu += parse_resource(requests["cpu"], "cpu")
        if "memory" in requests:
            total_memory += parse_resource(requests["memory"], "memory")

    return {
        "name": metadata.get("name", "unknown"),
        "namespace": metadata.get("namespace", "default"),
        "phase": status.get("phase", "Unknown"),
        "cpu_request": total_cpu,
        "memory_request": total_memory,
        "node_selector": spec.get("nodeSelector", {}),
        "tolerations": spec.get("tolerations", []),
        "affinity": spec.get("affinity", {}),
    }


def analyze_scheduling_event(event: dict[str, Any]) -> dict[str, Any]:
    """Analyze a scheduling event message."""
    message = event.get("message", "")
    reason = event.get("reason", "")

    result = {
        "original_message": message,
        "reason": "unknown",
        "detail": "",
    }

    if reason != "FailedScheduling":
        return result

    # Check for resource issues
    if "Insufficient cpu" in message:
        result["reason"] = "insufficient_resources"
        result["detail"] = "cpu"
    elif "Insufficient memory" in message:
        result["reason"] = "insufficient_resources"
        result["detail"] = "memory"
    elif "Insufficient nvidia.com/gpu" in message or "Insufficient gpu" in message.lower():
        result["reason"] = "insufficient_resources"
        result["detail"] = "gpu"

    # Check for node selector mismatch
    elif "node selector" in message.lower() or "didn't match Pod's node selector" in message:
        result["reason"] = "node_selector_mismatch"
        result["detail"] = "No nodes match the pod's nodeSelector"

    # Check for taints
    elif "taints that the pod didn't tolerate" in message:
        result["reason"] = "taint_not_tolerated"
        result["detail"] = "Pod lacks tolerations for node taints"

    # Check for PVC issues
    elif "persistentvolumeclaim" in message.lower() or "pvc" in message.lower():
        result["reason"] = "pvc_issue"
        result["detail"] = "PVC not bound or not found"

    # Check for affinity
    elif "affinity" in message.lower():
        result["reason"] = "affinity_conflict"
        result["detail"] = "Affinity/anti-affinity rules cannot be satisfied"

    # Check for topology spread
    elif "topology spread" in message.lower():
        result["reason"] = "topology_constraint"
        result["detail"] = "Topology spread constraints cannot be satisfied"

    return result


def diagnose_resource_fit(pod: dict[str, Any], nodes: list[dict[str, Any]]) -> dict[str, Any]:
    """Check if pod fits on any node by resources."""
    spec = pod.get("spec", {})

    # Sum resource requests
    total_cpu = 0.0
    total_memory = 0.0

    for container in spec.get("containers", []):
        resources = container.get("resources", {})
        requests = resources.get("requests", {})
        if "cpu" in requests:
            total_cpu += parse_resource(requests["cpu"], "cpu")
        if "memory" in requests:
            total_memory += parse_resource(requests["memory"], "memory")

    fits_any = False
    max_cpu = 0.0
    max_memory = 0.0

    for node in nodes:
        allocatable = node.get("status", {}).get("allocatable", {})
        node_cpu = parse_resource(allocatable.get("cpu", "0"), "cpu")
        node_memory = parse_resource(allocatable.get("memory", "0"), "memory")

        max_cpu = max(max_cpu, node_cpu)
        max_memory = max(max_memory, node_memory)

        if node_cpu >= total_cpu and node_memory >= total_memory:
            fits_any = True

    return {
        "fits_any_node": fits_any,
        "pod_cpu": total_cpu,
        "pod_memory": total_memory,
        "max_node_cpu": max_cpu,
        "max_node_memory": max_memory,
    }


def diagnose_node_selector(pod: dict[str, Any], nodes: list[dict[str, Any]]) -> dict[str, Any]:
    """Check if any nodes match the pod's nodeSelector."""
    spec = pod.get("spec", {})
    selector = spec.get("nodeSelector", {})

    if not selector:
        return {"matching_nodes": len(nodes), "selector": {}}

    matching = 0
    for node in nodes:
        labels = node.get("metadata", {}).get("labels", {})
        if all(labels.get(k) == v for k, v in selector.items()):
            matching += 1

    return {
        "matching_nodes": matching,
        "selector": selector,
        "total_nodes": len(nodes),
    }


def diagnose_taints(pod: dict[str, Any], nodes: list[dict[str, Any]]) -> dict[str, Any]:
    """Check if pod tolerates node taints."""
    spec = pod.get("spec", {})
    tolerations = spec.get("tolerations", [])

    untolerated = []

    for node in nodes:
        node_taints = node.get("spec", {}).get("taints", [])
        for taint in node_taints:
            if taint.get("effect") in ["NoSchedule", "NoExecute"]:
                # Check if tolerated
                tolerated = False
                for tol in tolerations:
                    if tol.get("operator") == "Exists" and (not tol.get("key") or tol.get("key") == taint.get("key")):
                        tolerated = True
                        break
                    if tol.get("key") == taint.get("key"):
                        if tol.get("operator") == "Exists":
                            tolerated = True
                            break
                        if tol.get("value") == taint.get("value") and tol.get("effect") == taint.get("effect"):
                            tolerated = True
                            break

                if not tolerated:
                    taint_info = {"key": taint.get("key"), "value": taint.get("value"), "effect": taint.get("effect")}
                    if taint_info not in untolerated:
                        untolerated.append(taint_info)

    return {
        "untolerated_taints": untolerated,
        "pod_tolerations": tolerations,
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get fix recommendations based on diagnosis."""
    recs = []
    reason = diagnosis.get("reason", "unknown")

    if reason == "insufficient_resources":
        detail = diagnosis.get("detail", "")
        recs.append(f"Reduce {detail} requests if over-provisioned")
        recs.append("Scale up cluster or add nodes with more capacity")
        recs.append("Check if other pods can be evicted or rescheduled")
        if "gpu" in detail.lower():
            recs.append("Add GPU nodes to the cluster")

    elif reason == "node_selector_mismatch":
        recs.append("Check node labels: kubectl get nodes --show-labels")
        recs.append("Add missing labels to nodes: kubectl label node <name> <key>=<value>")
        recs.append("Remove or adjust nodeSelector if incorrect")

    elif reason == "taint_not_tolerated":
        taints = diagnosis.get("untolerated_taints", [])
        for taint in taints[:3]:
            recs.append(f"Add toleration for {taint.get('key')}={taint.get('value')}:{taint.get('effect')}")
        recs.append("Or remove taint from nodes: kubectl taint nodes <name> <key>-")

    elif reason == "pvc_issue":
        recs.append("Check PVC status: kubectl get pvc")
        recs.append("Ensure StorageClass exists and can provision")
        recs.append("Check if PV exists and is in Available state")

    elif reason == "affinity_conflict":
        recs.append("Review pod affinity/anti-affinity rules")
        recs.append("Ensure required pods exist for affinity")
        recs.append("Consider using preferredDuringScheduling instead of required")

    elif reason == "topology_constraint":
        recs.append("Check topology labels on nodes")
        recs.append("Reduce whenUnsatisfiable to ScheduleAnyway for less strict scheduling")

    else:
        recs.append("Check pod events: kubectl describe pod <name>")
        recs.append("Check scheduler logs: kubectl logs -n kube-system -l component=kube-scheduler")

    return recs


def analyze_pending_pod(
    pod: dict[str, Any],
    events: list[dict[str, Any]],
    nodes: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Analyze a pending pod and diagnose the issue."""
    diagnosis = {
        "pod_name": pod.get("metadata", {}).get("name", "unknown"),
        "namespace": pod.get("metadata", {}).get("namespace", "default"),
        "reason": "unknown",
        "detail": "",
        "recommendations": [],
    }

    # Analyze events first
    for event in events:
        event_analysis = analyze_scheduling_event(event)
        if event_analysis["reason"] != "unknown":
            diagnosis["reason"] = event_analysis["reason"]
            diagnosis["detail"] = event_analysis["detail"]
            break

    # If we have nodes, do deeper diagnosis
    if nodes:
        if diagnosis["reason"] == "insufficient_resources":
            fit = diagnose_resource_fit(pod, nodes)
            diagnosis["resource_fit"] = fit
        elif diagnosis["reason"] == "node_selector_mismatch":
            selector = diagnose_node_selector(pod, nodes)
            diagnosis["node_selector"] = selector
        elif diagnosis["reason"] == "taint_not_tolerated":
            taints = diagnose_taints(pod, nodes)
            diagnosis["taints"] = taints

    diagnosis["recommendations"] = get_recommendations(diagnosis)

    return diagnosis


def main():
    """Run pending pod analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Analyze pending pod issues")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("files", nargs="*", help="YAML files (pods, events, nodes)")
    args = parser.parse_args()

    pods = []
    events = []
    nodes = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc:
                        kind = doc.get("kind", "")
                        if kind == "Pod":
                            pods.append(doc)
                        elif kind == "Event":
                            events.append(doc)
                        elif kind == "Node":
                            nodes.append(doc)

    if not pods:
        print("No pods found")
        sys.exit(0)

    results = []
    for pod in pods:
        if pod.get("status", {}).get("phase") == "Pending":
            diagnosis = analyze_pending_pod(pod, events, nodes if nodes else None)
            results.append(diagnosis)

    if args.json:
        print(json.dumps({"diagnoses": results}, indent=2))
    else:
        for diag in results:
            print(f"Pod: {diag['namespace']}/{diag['pod_name']}")
            print(f"  Reason: {diag['reason']}")
            print(f"  Detail: {diag['detail']}")
            print("  Recommendations:")
            for rec in diag["recommendations"]:
                print(f"    - {rec}")
            print()

    sys.exit(0)


if __name__ == "__main__":
    main()
