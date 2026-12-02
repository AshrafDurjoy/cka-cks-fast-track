#!/usr/bin/env python3
"""
Service Endpoint Troubleshooter

Diagnoses why Services have no endpoints:
- Selector mismatch (labels don't match)
- No matching pods
- Pods not ready (readiness probe failing)
- Port mismatch (targetPort vs containerPort)

Sources (snippets, not opened):
- Service selector -> matching Pod labels -> readiness -> EndpointSlices
- Empty endpoints usually means selector typo or unready Pod
- Kubernetes keeps list up to date with ready pods matching selector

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


def selector_matches_pod(service: dict[str, Any], pod: dict[str, Any]) -> bool:
    """Check if service selector matches pod labels."""
    svc_ns = service.get("metadata", {}).get("namespace", "default")
    pod_ns = pod.get("metadata", {}).get("namespace", "default")

    if svc_ns != pod_ns:
        return False

    selector = service.get("spec", {}).get("selector", {})
    if not selector:
        return False

    pod_labels = pod.get("metadata", {}).get("labels", {})

    return all(pod_labels.get(k) == v for k, v in selector.items())


def is_pod_ready(pod: dict[str, Any]) -> bool:
    """Check if pod is ready."""
    status = pod.get("status", {})
    conditions = status.get("conditions", [])

    for cond in conditions:
        if cond.get("type") == "Ready":
            return cond.get("status") == "True"

    return False


def check_port_match(service: dict[str, Any], pod: dict[str, Any]) -> dict[str, Any]:
    """Check if service targetPort matches container port."""
    svc_ports = service.get("spec", {}).get("ports", [])
    containers = pod.get("spec", {}).get("containers", [])

    # Build set of container ports
    container_ports = {}
    for container in containers:
        for port in container.get("ports", []):
            port_num = port.get("containerPort")
            port_name = port.get("name", "")
            if port_num:
                container_ports[port_num] = port_name
                if port_name:
                    container_ports[port_name] = port_num

    # Check each service port
    mismatches = []
    matches = []
    for svc_port in svc_ports:
        target = svc_port.get("targetPort", svc_port.get("port"))

        if isinstance(target, int):
            if target in container_ports:
                matches.append(target)
            else:
                mismatches.append({"targetPort": target, "containerPorts": list(container_ports.keys())})
        elif isinstance(target, str):
            if target in container_ports:
                matches.append(target)
            else:
                mismatches.append({"targetPort": target, "containerPorts": list(container_ports.keys())})

    return {
        "ports_match": len(mismatches) == 0 and len(matches) > 0,
        "matches": matches,
        "mismatches": mismatches,
    }


def analyze_endpoints(service: dict[str, Any], pods: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze service endpoints."""
    svc_name = service.get("metadata", {}).get("name", "unknown")
    svc_ns = service.get("metadata", {}).get("namespace", "default")

    matching = []
    ready = []

    for pod in pods:
        if selector_matches_pod(service, pod):
            matching.append(pod)
            if is_pod_ready(pod):
                ready.append(pod)

    return {
        "service": f"{svc_ns}/{svc_name}",
        "matching_pods": len(matching),
        "ready_pods": len(ready),
        "has_issue": len(ready) == 0,
        "matching_pod_names": [p.get("metadata", {}).get("name") for p in matching],
        "ready_pod_names": [p.get("metadata", {}).get("name") for p in ready],
    }


def diagnose_service(service: dict[str, Any], pods: list[dict[str, Any]]) -> dict[str, Any]:
    """Diagnose why service has no endpoints."""
    svc_name = service.get("metadata", {}).get("name", "unknown")
    svc_ns = service.get("metadata", {}).get("namespace", "default")
    selector = service.get("spec", {}).get("selector", {})

    # Find matching pods
    matching = [p for p in pods if selector_matches_pod(service, p)]
    ready = [p for p in matching if is_pod_ready(p)]

    # Check for no selector
    if not selector:
        return {
            "service": f"{svc_ns}/{svc_name}",
            "issue": "no_selector",
            "detail": "Service has no selector (external or headless)",
        }

    # Check for selector mismatch
    if not matching:
        return {
            "service": f"{svc_ns}/{svc_name}",
            "issue": "selector_mismatch",
            "detail": "No pods match the selector",
            "selector": selector,
        }

    # Check for no ready pods
    if matching and not ready:
        return {
            "service": f"{svc_ns}/{svc_name}",
            "issue": "no_ready_pods",
            "detail": f"{len(matching)} pods match but none are ready",
            "matching_pods": [p.get("metadata", {}).get("name") for p in matching],
        }

    # Check for port mismatch
    for pod in ready:
        port_check = check_port_match(service, pod)
        if not port_check["ports_match"]:
            return {
                "service": f"{svc_ns}/{svc_name}",
                "issue": "port_mismatch",
                "detail": "Service targetPort doesn't match container port",
                "mismatches": port_check["mismatches"],
            }

    # Everything looks OK
    return {
        "service": f"{svc_ns}/{svc_name}",
        "issue": "none",
        "detail": f"Service has {len(ready)} ready endpoints",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get fix recommendations."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "selector_mismatch":
        selector = diagnosis.get("selector", {})
        recs.append(f"Check pod labels match selector: {selector}")
        recs.append("kubectl get pods -n <ns> --show-labels")
        recs.append("Labels are case-sensitive (app: Web != app: web)")

    elif issue == "no_ready_pods":
        recs.append("Check pod readiness: kubectl describe pod <name>")
        recs.append("Check readiness probe: is the probe endpoint responding?")
        recs.append("Check container logs: kubectl logs <pod>")

    elif issue == "port_mismatch":
        recs.append("Check targetPort matches containerPort")
        recs.append("kubectl get svc <name> -o yaml")
        recs.append("kubectl get pod <name> -o yaml | grep containerPort")

    elif issue == "no_selector":
        recs.append("Service has no selector - this is intentional for external services")
        recs.append("Create Endpoints manually if needed")

    else:
        recs.append("Check endpoints: kubectl get endpoints <service>")
        recs.append("Check events: kubectl get events -n <ns>")

    return recs


def analyze_service(service: dict[str, Any], pods: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze a service and return diagnosis."""
    diagnosis = diagnose_service(service, pods)
    diagnosis["recommendations"] = get_recommendations(diagnosis)
    return diagnosis


def main():
    """Run service endpoint analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Troubleshoot service endpoints")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("files", nargs="*", help="YAML files (services, pods)")
    args = parser.parse_args()

    services = []
    pods = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc:
                        kind = doc.get("kind", "")
                        if kind == "Service":
                            services.append(doc)
                        elif kind == "Pod":
                            pods.append(doc)

    if not services:
        print("No services found")
        sys.exit(0)

    results = []
    for service in services:
        diagnosis = analyze_service(service, pods)
        results.append(diagnosis)

    if args.json:
        print(json.dumps({"diagnoses": results}, indent=2))
    else:
        for diag in results:
            print(f"Service: {diag['service']}")
            print(f"  Issue: {diag['issue']}")
            print(f"  Detail: {diag.get('detail', 'N/A')}")
            print("  Recommendations:")
            for rec in diag["recommendations"]:
                print(f"    - {rec}")
            print()

    sys.exit(0)


if __name__ == "__main__":
    main()
