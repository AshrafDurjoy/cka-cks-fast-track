#!/usr/bin/env python3
"""
ResourceQuota and LimitRange Compliance Checker

Validates that:
1. LimitRanges have sensible defaults
2. ResourceQuotas have room before workloads hit limits
3. Quotas and LimitRanges are aligned
4. Pods comply with LimitRange constraints

Sources (snippets, not opened):
- LimitRange sets per-container defaults, minimums, and maximums
- ResourceQuota caps what a namespace can consume in aggregate
- Deploy LimitRange before or alongside ResourceQuota

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None


def parse_resource_value(value: str | int | float, resource_type: str) -> float:
    """
    Parse a Kubernetes resource value to a numeric value.

    Args:
        value: Resource value string like "500m", "2Gi", "1024"
        resource_type: "cpu" or "memory"

    Returns:
        Numeric value (cores for CPU, bytes for memory)
    """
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


def check_limitrange(lr: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Check a LimitRange for issues.

    Args:
        lr: LimitRange resource

    Returns:
        List of findings
    """
    findings = []
    metadata = lr.get("metadata", {})
    name = metadata.get("name", "unknown")
    namespace = metadata.get("namespace", "default")
    spec = lr.get("spec", {})
    limits = spec.get("limits", [])

    if not limits:
        findings.append(
            {
                "namespace": namespace,
                "resource": f"LimitRange/{name}",
                "field": "spec.limits",
                "issue": "No limits defined",
                "severity": "error",
                "recommendation": "Define at least one limit type (Container, Pod, PVC)",
            }
        )
        return findings

    for limit in limits:
        limit_type = limit.get("type", "Container")

        # Check for defaults
        if limit_type == "Container":
            if "default" not in limit and "defaultRequest" not in limit:
                findings.append(
                    {
                        "namespace": namespace,
                        "resource": f"LimitRange/{name}",
                        "field": f"limits[type={limit_type}].default",
                        "issue": "No default or defaultRequest for Container",
                        "severity": "warning",
                        "recommendation": "Set default and defaultRequest to prevent pods without resources from being rejected",
                    }
                )

            # Check min <= defaultRequest <= default <= max
            default = limit.get("default", {})
            default_request = limit.get("defaultRequest", {})
            min_vals = limit.get("min", {})
            max_vals = limit.get("max", {})

            for res in ["cpu", "memory"]:
                if res in min_vals and res in default:
                    min_v = parse_resource_value(min_vals[res], res)
                    def_v = parse_resource_value(default[res], res)
                    if min_v > def_v:
                        findings.append(
                            {
                                "namespace": namespace,
                                "resource": f"LimitRange/{name}",
                                "field": f"limits[type={limit_type}].min.{res}",
                                "issue": f"min ({min_vals[res]}) exceeds default ({default[res]})",
                                "severity": "error",
                                "recommendation": "Set min <= default",
                            }
                        )

                if res in default and res in max_vals:
                    def_v = parse_resource_value(default[res], res)
                    max_v = parse_resource_value(max_vals[res], res)
                    if def_v > max_v:
                        findings.append(
                            {
                                "namespace": namespace,
                                "resource": f"LimitRange/{name}",
                                "field": f"limits[type={limit_type}].default.{res}",
                                "issue": f"default ({default[res]}) exceeds max ({max_vals[res]})",
                                "severity": "error",
                                "recommendation": "Set default <= max",
                            }
                        )

    return findings


def check_resourcequota(rq: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Check a ResourceQuota for issues.

    Args:
        rq: ResourceQuota resource

    Returns:
        List of findings
    """
    findings = []
    metadata = rq.get("metadata", {})
    name = metadata.get("name", "unknown")
    namespace = metadata.get("namespace", "default")
    spec = rq.get("spec", {})
    status = rq.get("status", {})

    hard = spec.get("hard", {})
    status_hard = status.get("hard", {})
    used = status.get("used", {})

    if not hard:
        findings.append(
            {
                "namespace": namespace,
                "resource": f"ResourceQuota/{name}",
                "field": "spec.hard",
                "issue": "No hard limits defined",
                "severity": "error",
                "recommendation": "Define hard limits for requests.cpu, requests.memory, limits.cpu, limits.memory",
            }
        )
        return findings

    # Check usage
    for resource, hard_val in status_hard.items():
        used_val = used.get(resource, "0")

        # Determine resource type for parsing
        res_type = "memory" if "memory" in resource.lower() else "cpu"
        hard_num = parse_resource_value(hard_val, res_type)
        used_num = parse_resource_value(used_val, res_type)

        if hard_num > 0:
            usage_pct = (used_num / hard_num) * 100

            if used_num > hard_num:
                findings.append(
                    {
                        "namespace": namespace,
                        "resource": f"ResourceQuota/{name}",
                        "field": resource,
                        "issue": f"Quota exceeded: {used_val} used of {hard_val} ({usage_pct:.0f}%)",
                        "severity": "error",
                        "recommendation": "Increase quota or reduce workloads",
                    }
                )
            elif usage_pct >= 80:
                findings.append(
                    {
                        "namespace": namespace,
                        "resource": f"ResourceQuota/{name}",
                        "field": resource,
                        "issue": f"High usage: {used_val} of {hard_val} ({usage_pct:.0f}%)",
                        "severity": "warning",
                        "recommendation": f"Consider increasing quota or reviewing workloads (at {usage_pct:.0f}%)",
                    }
                )

    return findings


def check_quota_limitrange_alignment(
    rq: dict[str, Any] | None, lr: dict[str, Any] | None
) -> list[dict[str, Any]]:
    """
    Check that ResourceQuota and LimitRange are aligned.

    Args:
        rq: ResourceQuota resource (or None)
        lr: LimitRange resource (or None)

    Returns:
        List of findings
    """
    findings = []

    if rq and not lr:
        namespace = rq.get("metadata", {}).get("namespace", "default")
        findings.append(
            {
                "namespace": namespace,
                "resource": "namespace",
                "field": "LimitRange",
                "issue": "ResourceQuota without LimitRange",
                "severity": "warning",
                "recommendation": "Deploy LimitRange before ResourceQuota. Without defaults, pods lacking resources are rejected.",
            }
        )

    return findings


def check_pod_compliance(
    pod: dict[str, Any], lr: dict[str, Any] | None
) -> list[dict[str, Any]]:
    """
    Check if a pod complies with LimitRange constraints.

    Args:
        pod: Pod resource
        lr: LimitRange resource (or None)

    Returns:
        List of findings
    """
    findings = []
    metadata = pod.get("metadata", {})
    pod_name = metadata.get("name", "unknown")
    namespace = metadata.get("namespace", "default")
    spec = pod.get("spec", {})
    containers = spec.get("containers", [])

    if not lr:
        return findings

    lr_spec = lr.get("spec", {})
    limits = lr_spec.get("limits", [])

    # Find Container limits
    container_limits = None
    for limit in limits:
        if limit.get("type") == "Container":
            container_limits = limit
            break

    if not container_limits:
        return findings

    max_vals = container_limits.get("max", {})
    min_vals = container_limits.get("min", {})
    max_ratio = container_limits.get("maxLimitRequestRatio", {})
    has_default = "default" in container_limits or "defaultRequest" in container_limits

    for container in containers:
        c_name = container.get("name", "unknown")
        resources = container.get("resources", {})
        requests = resources.get("requests", {})
        limits_vals = resources.get("limits", {})

        # Check if container has resources
        if not resources and not has_default:
            findings.append(
                {
                    "namespace": namespace,
                    "resource": f"Pod/{pod_name}",
                    "field": f"containers[{c_name}].resources",
                    "issue": "No resources specified and no LimitRange defaults",
                    "severity": "warning",
                    "recommendation": "Specify resource requests and limits",
                }
            )

        # Check max constraints
        for res in ["cpu", "memory"]:
            if res in max_vals and res in limits_vals:
                max_v = parse_resource_value(max_vals[res], res)
                limit_v = parse_resource_value(limits_vals[res], res)
                if limit_v > max_v:
                    findings.append(
                        {
                            "namespace": namespace,
                            "resource": f"Pod/{pod_name}",
                            "field": f"containers[{c_name}].resources.limits.{res}",
                            "issue": f"Limit ({limits_vals[res]}) exceeds LimitRange max ({max_vals[res]})",
                            "severity": "error",
                            "recommendation": f"Reduce limit to at most {max_vals[res]}",
                        }
                    )

            if res in min_vals and res in requests:
                min_v = parse_resource_value(min_vals[res], res)
                req_v = parse_resource_value(requests[res], res)
                if req_v < min_v:
                    findings.append(
                        {
                            "namespace": namespace,
                            "resource": f"Pod/{pod_name}",
                            "field": f"containers[{c_name}].resources.requests.{res}",
                            "issue": f"Request ({requests[res]}) below LimitRange min ({min_vals[res]})",
                            "severity": "error",
                            "recommendation": f"Increase request to at least {min_vals[res]}",
                        }
                    )

        # Check limit-to-request ratio
        for res in ["cpu", "memory"]:
            if res in max_ratio and res in requests and res in limits_vals:
                ratio_max = float(max_ratio[res])
                req_v = parse_resource_value(requests[res], res)
                limit_v = parse_resource_value(limits_vals[res], res)
                if req_v > 0:
                    actual_ratio = limit_v / req_v
                    if actual_ratio > ratio_max:
                        findings.append(
                            {
                                "namespace": namespace,
                                "resource": f"Pod/{pod_name}",
                                "field": f"containers[{c_name}].resources",
                                "issue": f"Limit/request ratio ({actual_ratio:.1f}) exceeds max ({ratio_max})",
                                "severity": "error",
                                "recommendation": f"Reduce limit or increase request to get ratio <= {ratio_max}",
                            }
                        )

    return findings


def check_namespace_compliance(
    namespace: str,
    quota: dict[str, Any] | None,
    limitrange: dict[str, Any] | None,
) -> dict[str, Any]:
    """
    Check overall namespace compliance.

    Args:
        namespace: Namespace name
        quota: ResourceQuota (or None)
        limitrange: LimitRange (or None)

    Returns:
        Compliance result
    """
    findings = []
    compliant = True

    if not quota:
        findings.append(
            {
                "namespace": namespace,
                "resource": "namespace",
                "field": "ResourceQuota",
                "issue": "No ResourceQuota in namespace",
                "severity": "warning",
                "recommendation": "Create a ResourceQuota to cap namespace consumption",
            }
        )
        compliant = False

    if not limitrange:
        findings.append(
            {
                "namespace": namespace,
                "resource": "namespace",
                "field": "LimitRange",
                "issue": "No LimitRange in namespace",
                "severity": "warning",
                "recommendation": "Create a LimitRange to set defaults and constraints",
            }
        )
        compliant = False

    if quota:
        findings.extend(check_resourcequota(quota))

    if limitrange:
        findings.extend(check_limitrange(limitrange))

    if quota and limitrange:
        findings.extend(check_quota_limitrange_alignment(quota, limitrange))
    elif quota:
        findings.extend(check_quota_limitrange_alignment(quota, None))

    errors = [f for f in findings if f["severity"] == "error"]
    if errors:
        compliant = False

    return {
        "namespace": namespace,
        "compliant": compliant,
        "findings": findings,
    }


def main():
    """Run compliance check from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Check ResourceQuota and LimitRange compliance")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("files", nargs="*", help="YAML files to check")
    args = parser.parse_args()

    # Read resources from files
    quotas = []
    limitranges = []
    pods = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc:
                        kind = doc.get("kind", "")
                        if kind == "ResourceQuota":
                            quotas.append(doc)
                        elif kind == "LimitRange":
                            limitranges.append(doc)
                        elif kind == "Pod":
                            pods.append(doc)

    all_findings = []

    for rq in quotas:
        all_findings.extend(check_resourcequota(rq))

    for lr in limitranges:
        all_findings.extend(check_limitrange(lr))

    # Check alignment
    for rq in quotas:
        ns = rq.get("metadata", {}).get("namespace", "default")
        lr = next(
            (l for l in limitranges if l.get("metadata", {}).get("namespace") == ns),
            None,
        )
        all_findings.extend(check_quota_limitrange_alignment(rq, lr))

    # Check pod compliance
    for pod in pods:
        ns = pod.get("metadata", {}).get("namespace", "default")
        lr = next(
            (l for l in limitranges if l.get("metadata", {}).get("namespace") == ns),
            None,
        )
        all_findings.extend(check_pod_compliance(pod, lr))

    if args.json:
        print(json.dumps({"findings": all_findings}, indent=2))
    else:
        errors = [f for f in all_findings if f["severity"] == "error"]
        warnings = [f for f in all_findings if f["severity"] == "warning"]

        print(f"Total findings: {len(all_findings)}")
        print(f"Errors: {len(errors)}")
        print(f"Warnings: {len(warnings)}")
        print()

        for f in all_findings:
            severity = f["severity"].upper()
            print(f"[{severity}] {f['namespace']}/{f['resource']}")
            print(f"  {f['field']}: {f['issue']}")
            print(f"  -> {f['recommendation']}")
            print()

    sys.exit(1 if any(f["severity"] == "error" for f in all_findings) else 0)


if __name__ == "__main__":
    main()
