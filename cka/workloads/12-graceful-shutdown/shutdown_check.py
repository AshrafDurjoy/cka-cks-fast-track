#!/usr/bin/env python3
"""
Graceful shutdown checker for Kubernetes Deployments and StatefulSets.

Checks for:
- preStop hook with adequate sleep (5-15s recommended)
- terminationGracePeriodSeconds matching app drain time
- readinessProbe for endpoint removal
- minReadySeconds for rolling update safety

Sources (snippets, not opened):
- preStop sleep 5-15s lets data plane (endpoints, load balancer) converge before SIGTERM
- Default grace period is 30s
- Without preStop, traffic routes to terminating pods for several seconds
- Connection draining needs preStop, app signal handler, and minReadySeconds coordination

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None


def check_graceful_shutdown(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Check a Deployment or StatefulSet spec for graceful shutdown issues.

    Args:
        spec: Parsed Kubernetes manifest (dict)

    Returns:
        List of findings, each with container, issue, severity, recommendation
    """
    findings: list[dict[str, Any]] = []

    # Navigate to pod spec
    pod_spec = spec.get("spec", {}).get("template", {}).get("spec", {})
    if not pod_spec:
        return findings

    # Get terminationGracePeriodSeconds (default 30)
    grace_period = pod_spec.get("terminationGracePeriodSeconds", 30)

    # Get minReadySeconds from deployment/statefulset spec
    min_ready = spec.get("spec", {}).get("minReadySeconds", 0)

    # Track total preStop sleep time for grace period check
    max_prestop_sleep = 0

    containers = pod_spec.get("containers", [])
    for container in containers:
        name = container.get("name", "unknown")

        # Check preStop hook
        lifecycle = container.get("lifecycle", {})
        prestop = lifecycle.get("preStop", {})

        if not prestop:
            findings.append(
                {
                    "container": name,
                    "issue": "Missing preStop hook",
                    "severity": "warning",
                    "recommendation": "Add preStop with sleep 5-15s to let endpoints converge before SIGTERM",
                }
            )
        else:
            # Check preStop type and duration
            if "exec" in prestop:
                cmd = prestop["exec"].get("command", [])
                sleep_duration = parse_sleep_duration(cmd)
                max_prestop_sleep = max(max_prestop_sleep, sleep_duration)

                if 0 < sleep_duration < 5:
                    findings.append(
                        {
                            "container": name,
                            "issue": f"preStop sleep too short ({sleep_duration}s)",
                            "severity": "warning",
                            "recommendation": "Increase preStop sleep to 5-15s for endpoint convergence",
                        }
                    )
                elif sleep_duration == 0:
                    # No sleep found in command
                    findings.append(
                        {
                            "container": name,
                            "issue": "preStop exec has no sleep",
                            "severity": "info",
                            "recommendation": "Consider adding sleep 5-15s before graceful shutdown command",
                        }
                    )
            # httpGet preStop is fine, we just note it
            elif "httpGet" in prestop:
                # HTTP preStop is acceptable
                pass

        # Check readinessProbe
        if "readinessProbe" not in container:
            findings.append(
                {
                    "container": name,
                    "issue": "Missing readinessProbe",
                    "severity": "warning",
                    "recommendation": "Add readinessProbe so endpoints are removed when pod is terminating",
                }
            )

    # Check terminationGracePeriodSeconds vs preStop sleep
    if max_prestop_sleep > 0 and max_prestop_sleep + 10 > grace_period:
        findings.append(
            {
                "container": "pod",
                "issue": f"Insufficient grace period ({grace_period}s) for preStop ({max_prestop_sleep}s) + app shutdown",
                "severity": "error",
                "recommendation": f"Increase terminationGracePeriodSeconds to at least {max_prestop_sleep + 15}s",
            }
        )

    # Check minReadySeconds
    if min_ready == 0 and containers:
        findings.append(
            {
                "container": "deployment",
                "issue": "minReadySeconds is 0",
                "severity": "info",
                "recommendation": "Set minReadySeconds to match readinessProbe period for safer rollouts",
            }
        )

    return findings


def parse_sleep_duration(cmd: list[str]) -> int:
    """
    Extract sleep duration from a preStop exec command.

    Args:
        cmd: Command array, e.g. ["sh", "-c", "sleep 10"] or ["sleep", "15"]

    Returns:
        Sleep duration in seconds, or 0 if no sleep found
    """
    cmd_str = " ".join(cmd)

    # Match "sleep N" or "sleep N;"
    match = re.search(r"\bsleep\s+(\d+)", cmd_str)
    if match:
        return int(match.group(1))

    return 0


def check_yaml_file(path: Path) -> list[dict[str, Any]]:
    """
    Check a YAML file for graceful shutdown issues.

    Args:
        path: Path to YAML file

    Returns:
        List of findings
    """
    if yaml is None:
        raise ImportError("PyYAML is required for YAML parsing")

    content = path.read_text()
    docs = list(yaml.safe_load_all(content))

    findings = []
    for doc in docs:
        if doc is None:
            continue
        kind = doc.get("kind", "")
        if kind in ("Deployment", "StatefulSet", "DaemonSet", "Job"):
            doc_findings = check_graceful_shutdown(doc)
            for f in doc_findings:
                f["file"] = str(path)
                f["kind"] = kind
            findings.extend(doc_findings)

    return findings


def main():
    """Run checker on files from command line."""
    if len(sys.argv) < 2:
        print("Usage: shutdown_check.py <file.yaml> [file2.yaml ...]")
        sys.exit(1)

    total_errors = 0
    total_warnings = 0
    total_info = 0

    for arg in sys.argv[1:]:
        path = Path(arg)
        if not path.exists():
            print(f"File not found: {path}")
            continue

        findings = check_yaml_file(path)
        if findings:
            print(f"\n{path}:")
            for f in findings:
                severity = f["severity"].upper()
                if severity == "ERROR":
                    total_errors += 1
                    marker = "ERROR"
                elif severity == "WARNING":
                    total_warnings += 1
                    marker = "WARN"
                else:
                    total_info += 1
                    marker = "INFO"
                print(f"  [{marker}] {f['container']}: {f['issue']}")
                print(f"         -> {f['recommendation']}")
        else:
            print(f"\n{path}: OK")

    print(f"\nSummary: {total_errors} errors, {total_warnings} warnings, {total_info} info")
    sys.exit(1 if total_errors > 0 else 0)


if __name__ == "__main__":
    main()
