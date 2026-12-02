#!/usr/bin/env python3
"""
HPA Scaling Lag Analyzer

Analyzes Horizontal Pod Autoscalers for:
- Scaling lag estimation (time from metric change to pod ready)
- Cold start impact
- Configuration issues that increase lag
- Recommendations for spiky traffic

Sources (snippets, not opened):
- HPA runs every 15 seconds by default
- Default stabilization window is 300s for scale-up
- 90-150 seconds of scaling delay is normal
- CPU metric is a lagging indicator for traffic spikes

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


def parse_hpa(hpa: dict[str, Any]) -> dict[str, Any]:
    """Parse HPA into a simplified structure."""
    metadata = hpa.get("metadata", {})
    spec = hpa.get("spec", {})
    status = hpa.get("status", {})
    behavior = spec.get("behavior", {})

    scaleup = behavior.get("scaleUp", {})
    scaledown = behavior.get("scaleDown", {})

    return {
        "name": metadata.get("name", "unknown"),
        "namespace": metadata.get("namespace", "default"),
        "target": spec.get("scaleTargetRef", {}).get("name", "unknown"),
        "target_kind": spec.get("scaleTargetRef", {}).get("kind", "Deployment"),
        "min": spec.get("minReplicas", 1),
        "max": spec.get("maxReplicas", 10),
        "current": status.get("currentReplicas", 0),
        "desired": status.get("desiredReplicas", 0),
        "scaleup_window": scaleup.get("stabilizationWindowSeconds", 0),  # Default 0 for scale-up
        "scaledown_window": scaledown.get("stabilizationWindowSeconds", 300),  # Default 300
    }


def estimate_scaling_lag(hpa: dict[str, Any]) -> dict[str, Any]:
    """
    Estimate scaling lag for an HPA.

    Components:
    - HPA sync period: ~15 seconds
    - Stabilization window: 0s (scale-up default) or custom
    - Pod scheduling: ~1-5 seconds
    - Pod start time: varies
    """
    spec = hpa.get("spec", {})
    behavior = spec.get("behavior", {})
    scaleup = behavior.get("scaleUp", {})

    # HPA sync period (default 15s)
    hpa_cycle = 15

    # Stabilization window (default 0 for scale-up)
    stabilization = scaleup.get("stabilizationWindowSeconds", 0)

    # Minimum scaling lag (HPA cycle + scheduling)
    min_lag = hpa_cycle + 5

    # Total lag estimate
    scaleup_lag = min_lag + stabilization

    scaledown = behavior.get("scaleDown", {})
    scaledown_stabilization = scaledown.get("stabilizationWindowSeconds", 300)
    scaledown_lag = min_lag + scaledown_stabilization

    return {
        "scaleup_seconds": scaleup_lag,
        "scaledown_seconds": scaledown_lag,
        "components": {
            "hpa_cycle": hpa_cycle,
            "stabilization_window": stabilization,
            "scheduling": 5,
        },
    }


def check_hpa_issues(hpa: dict[str, Any]) -> list[dict[str, Any]]:
    """Check HPA for configuration issues."""
    issues = []
    metadata = hpa.get("metadata", {})
    name = metadata.get("name", "unknown")
    namespace = metadata.get("namespace", "default")
    spec = hpa.get("spec", {})

    min_replicas = spec.get("minReplicas", 1)
    max_replicas = spec.get("maxReplicas", 10)
    metrics = spec.get("metrics", [])

    # Check for fixed replicas
    if min_replicas >= max_replicas:
        issues.append({
            "namespace": namespace,
            "hpa": name,
            "issue": f"Fixed replicas: min ({min_replicas}) >= max ({max_replicas})",
            "severity": "warning",
            "recommendation": "Set maxReplicas higher than minReplicas to allow scaling",
        })

    # Check for CPU-only metric (lagging indicator)
    if metrics:
        metric_types = [m.get("type") for m in metrics]
        resource_names = [
            m.get("resource", {}).get("name")
            for m in metrics
            if m.get("type") == "Resource"
        ]
        if resource_names == ["cpu"] and len(metric_types) == 1:
            issues.append({
                "namespace": namespace,
                "hpa": name,
                "issue": "CPU-only metric is a lagging indicator for traffic spikes",
                "severity": "info",
                "recommendation": "Consider adding queue depth or request rate metrics with KEDA for spiky traffic",
            })

    # Check for no behavior configuration
    if not spec.get("behavior"):
        issues.append({
            "namespace": namespace,
            "hpa": name,
            "issue": "No scaling behavior configured (using defaults)",
            "severity": "info",
            "recommendation": "Configure behavior.scaleUp for faster response to traffic spikes",
        })

    return issues


def extract_scaleup_policy(hpa: dict[str, Any]) -> dict[str, Any]:
    """Extract scale-up policy from HPA."""
    spec = hpa.get("spec", {})
    behavior = spec.get("behavior", {})
    scaleup = behavior.get("scaleUp", {})

    policies = scaleup.get("policies", [
        {"type": "Percent", "value": 100, "periodSeconds": 15},
        {"type": "Pods", "value": 4, "periodSeconds": 15},
    ])
    select = scaleup.get("selectPolicy", "Max")

    return {
        "policies": policies,
        "select": select,
        "stabilization_window": scaleup.get("stabilizationWindowSeconds", 0),
    }


def estimate_cold_start(
    image_size_mb: int = 500,
    has_init_containers: bool = False,
    is_gpu: bool = False,
) -> int:
    """
    Estimate cold start time in seconds.

    Components:
    - Image pull: ~1 second per 100MB (cached: near-zero)
    - Init containers: varies
    - Container start: ~1-5 seconds
    - GPU: CUDA init, model loading
    """
    # Image pull (assume not cached worst case)
    pull_time = image_size_mb / 100

    # Init containers add time
    init_time = 30 if has_init_containers else 0

    # Container start
    start_time = 5

    # GPU overhead (CUDA init, model loading)
    gpu_time = 180 if is_gpu else 0  # 3 minutes typical for GPU inference

    return int(pull_time + init_time + start_time + gpu_time)


def get_recommendations(
    hpa: dict[str, Any],
    pod_start_time_secs: int = 30,
) -> list[str]:
    """Get recommendations to reduce scaling lag."""
    recs = []
    spec = hpa.get("spec", {})

    min_replicas = spec.get("minReplicas", 1)

    # Slow pod start time
    if pod_start_time_secs > 60:
        recs.append(f"Pod start time is {pod_start_time_secs}s. Consider increasing minReplicas to {min_replicas + 2} for warm capacity")
        recs.append("Pre-pull images with DaemonSet or prioritize image caching")

    if pod_start_time_secs > 120:
        recs.append("For GPU pods, consider predictive scaling (KEDA cron trigger) or warm pool")

    # No behavior tuning
    if not spec.get("behavior"):
        recs.append("Add behavior.scaleUp.stabilizationWindowSeconds: 0 for faster scale-up")

    # CPU-only metric
    metrics = spec.get("metrics", [])
    if metrics:
        resource_names = [m.get("resource", {}).get("name") for m in metrics if m.get("type") == "Resource"]
        if resource_names == ["cpu"]:
            recs.append("CPU is a lagging indicator. Consider KEDA with queue depth for proactive scaling")

    return recs


def parse_metric_targets(hpa: dict[str, Any]) -> dict[str, int]:
    """Parse metric targets from HPA."""
    targets = {}
    spec = hpa.get("spec", {})
    metrics = spec.get("metrics", [])

    for metric in metrics:
        if metric.get("type") == "Resource":
            resource = metric.get("resource", {})
            name = resource.get("name")
            target = resource.get("target", {})
            if target.get("type") == "Utilization":
                targets[name] = target.get("averageUtilization", 80)

    return targets


def analyze_hpas(hpas: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze a list of HPAs."""
    all_hpas = []
    all_issues = []

    for hpa in hpas:
        info = parse_hpa(hpa)
        lag = estimate_scaling_lag(hpa)
        info["lag"] = lag
        all_hpas.append(info)

        issues = check_hpa_issues(hpa)
        all_issues.extend(issues)

    return {
        "total": len(hpas),
        "hpas": all_hpas,
        "issues": all_issues,
    }


def main():
    """Run HPA analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Analyze HPA scaling lag")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("files", nargs="*", help="YAML files to analyze")
    args = parser.parse_args()

    hpas = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc and doc.get("kind") == "HorizontalPodAutoscaler":
                        hpas.append(doc)

    if not hpas:
        print("No HPAs found")
        sys.exit(0)

    summary = analyze_hpas(hpas)

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Total HPAs: {summary['total']}")
        print()

        for info in summary["hpas"]:
            print(f"{info['namespace']}/{info['name']} -> {info['target_kind']}/{info['target']}")
            print(f"  Replicas: {info['current']} (min: {info['min']}, max: {info['max']})")
            print(f"  Scale-up lag: ~{info['lag']['scaleup_seconds']}s")
            print(f"  Scale-down lag: ~{info['lag']['scaledown_seconds']}s")
            print()

        if summary["issues"]:
            print("Issues:")
            for issue in summary["issues"]:
                print(f"  [{issue['severity'].upper()}] {issue['namespace']}/{issue['hpa']}")
                print(f"    {issue['issue']}")
                print(f"    -> {issue['recommendation']}")
                print()

    sys.exit(0)


if __name__ == "__main__":
    main()
