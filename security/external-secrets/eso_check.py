#!/usr/bin/env python3
"""
External Secrets Operator (ESO) manifest checker.

Checks ExternalSecret and SecretStore manifests for:
- refreshInterval presence and reasonable value
- secretStoreRef presence and kind
- target configuration (creationPolicy, deletionPolicy)
- data or dataFrom presence

Sources (snippets, not opened):
- ESO syncs from external managers with configurable refresh intervals
- Combined with pod restart for zero-downtime rotation
- ArgoCD and FluxCD need ESO for GitOps secret rotation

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


def check_external_secret(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Check an ExternalSecret manifest for issues.

    Args:
        spec: Parsed Kubernetes manifest (dict)

    Returns:
        List of findings, each with issue, severity, recommendation
    """
    findings: list[dict[str, Any]] = []

    es_spec = spec.get("spec", {})
    if not es_spec:
        return findings

    # Check refreshInterval
    refresh = es_spec.get("refreshInterval")
    if not refresh:
        findings.append(
            {
                "field": "refreshInterval",
                "issue": "Missing refreshInterval",
                "severity": "warning",
                "recommendation": "Set refreshInterval (e.g., 1h) so secrets sync on rotation",
            }
        )
    else:
        # Check if interval is too long
        seconds = parse_duration_seconds(refresh)
        if seconds and seconds > 86400:  # 24 hours
            findings.append(
                {
                    "field": "refreshInterval",
                    "issue": f"refreshInterval too long ({refresh})",
                    "severity": "warning",
                    "recommendation": "Consider a shorter interval (1h-24h) for timely rotation",
                }
            )

    # Check secretStoreRef
    store_ref = es_spec.get("secretStoreRef")
    if not store_ref:
        findings.append(
            {
                "field": "secretStoreRef",
                "issue": "Missing secretStoreRef",
                "severity": "error",
                "recommendation": "Reference a SecretStore or ClusterSecretStore",
            }
        )
    else:
        kind = store_ref.get("kind", "SecretStore")
        if kind not in ("SecretStore", "ClusterSecretStore"):
            findings.append(
                {
                    "field": "secretStoreRef.kind",
                    "issue": f"Invalid secretStoreRef kind: {kind}",
                    "severity": "error",
                    "recommendation": "Use SecretStore or ClusterSecretStore",
                }
            )

    # Check target
    target = es_spec.get("target")
    if not target:
        findings.append(
            {
                "field": "target",
                "issue": "Missing target",
                "severity": "error",
                "recommendation": "Specify target.name for the generated Secret",
            }
        )
    else:
        # Check creationPolicy
        creation = target.get("creationPolicy", "Owner")
        if creation == "Orphan":
            findings.append(
                {
                    "field": "target.creationPolicy",
                    "issue": "creationPolicy Orphan creates unmanaged Secrets",
                    "severity": "warning",
                    "recommendation": "Use Owner or Merge for managed lifecycle",
                }
            )

        # Check deletionPolicy
        deletion = target.get("deletionPolicy", "Delete")
        if deletion == "Retain":
            findings.append(
                {
                    "field": "target.deletionPolicy",
                    "issue": "deletionPolicy Retain leaves Secrets after ExternalSecret deletion",
                    "severity": "info",
                    "recommendation": "Use Delete unless you need to retain rotated secrets",
                }
            )

    # Check data or dataFrom
    data = es_spec.get("data", [])
    data_from = es_spec.get("dataFrom", [])
    if not data and not data_from:
        findings.append(
            {
                "field": "data/dataFrom",
                "issue": "Missing data or dataFrom",
                "severity": "error",
                "recommendation": "Specify data for individual keys or dataFrom for extraction",
            }
        )

    return findings


def check_secret_store(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Check a SecretStore or ClusterSecretStore manifest.

    Args:
        spec: Parsed Kubernetes manifest (dict)

    Returns:
        List of findings
    """
    findings: list[dict[str, Any]] = []

    store_spec = spec.get("spec", {})
    if not store_spec:
        return findings

    # Check provider
    provider = store_spec.get("provider")
    if not provider:
        findings.append(
            {
                "field": "provider",
                "issue": "Missing provider",
                "severity": "error",
                "recommendation": "Configure a provider (vault, aws, azurekv, gcpsm, etc.)",
            }
        )

    return findings


def parse_duration_seconds(duration: str) -> int | None:
    """
    Parse a Kubernetes duration string to seconds.

    Args:
        duration: Duration like "1h", "30m", "1h30m", "300s"

    Returns:
        Seconds, or None if parsing fails
    """
    total = 0
    remaining = duration

    # Match hours
    match = re.search(r"(\d+)h", remaining)
    if match:
        total += int(match.group(1)) * 3600
        remaining = remaining.replace(match.group(0), "")

    # Match minutes
    match = re.search(r"(\d+)m", remaining)
    if match:
        total += int(match.group(1)) * 60
        remaining = remaining.replace(match.group(0), "")

    # Match seconds
    match = re.search(r"(\d+)s", remaining)
    if match:
        total += int(match.group(1))
        remaining = remaining.replace(match.group(0), "")

    # If nothing was parsed, return None
    if total == 0 and not re.search(r"\d+[hms]", duration):
        return None

    return total


def check_yaml_file(path: Path) -> list[dict[str, Any]]:
    """
    Check a YAML file for ESO issues.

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
        if kind == "ExternalSecret":
            doc_findings = check_external_secret(doc)
            for f in doc_findings:
                f["file"] = str(path)
                f["kind"] = kind
            findings.extend(doc_findings)
        elif kind in ("SecretStore", "ClusterSecretStore"):
            doc_findings = check_secret_store(doc)
            for f in doc_findings:
                f["file"] = str(path)
                f["kind"] = kind
            findings.extend(doc_findings)

    return findings


def main():
    """Run checker on files from command line."""
    if len(sys.argv) < 2:
        print("Usage: eso_check.py <file.yaml> [file2.yaml ...]")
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
                print(f"  [{marker}] {f['field']}: {f['issue']}")
                print(f"         -> {f['recommendation']}")
        else:
            print(f"\n{path}: OK")

    print(f"\nSummary: {total_errors} errors, {total_warnings} warnings, {total_info} info")
    sys.exit(1 if total_errors > 0 else 0)


if __name__ == "__main__":
    main()
