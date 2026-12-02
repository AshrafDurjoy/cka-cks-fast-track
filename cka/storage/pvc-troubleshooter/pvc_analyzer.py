#!/usr/bin/env python3
"""
PVC Troubleshooter

Diagnoses PersistentVolumeClaim binding issues:
- No matching PV
- Storage class not found
- Capacity mismatch
- Access mode mismatch
- PV Released/Failed state

Sources (snippets, not opened):
- PVC stays Pending until a matching PV is found/created
- Matching: capacity, accessModes, storageClassName
- Dynamic provisioning creates PV automatically
- Static: must have Available PV matching requirements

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


def parse_storage_size(size_str: str) -> int:
    """Parse Kubernetes storage size to bytes."""
    if not size_str:
        return 0

    units = {
        "Ki": 1024,
        "Mi": 1024 ** 2,
        "Gi": 1024 ** 3,
        "Ti": 1024 ** 4,
        "K": 1000,
        "M": 1000 ** 2,
        "G": 1000 ** 3,
        "T": 1000 ** 4,
    }

    match = re.match(r"(\d+)(\w*)", size_str)
    if match:
        value = int(match.group(1))
        unit = match.group(2)
        return value * units.get(unit, 1)

    return 0


def get_pvc_status(pvc: dict[str, Any]) -> str:
    """Get PVC status phase."""
    return pvc.get("status", {}).get("phase", "Unknown")


def pv_is_available(pv: dict[str, Any]) -> bool:
    """Check if PV is available for binding."""
    return pv.get("status", {}).get("phase") == "Available"


def capacity_matches(pvc: dict[str, Any], pv: dict[str, Any]) -> bool:
    """Check if PV capacity satisfies PVC request."""
    pvc_request = pvc.get("spec", {}).get("resources", {}).get("requests", {}).get("storage", "0")
    pv_capacity = pv.get("spec", {}).get("capacity", {}).get("storage", "0")

    pvc_bytes = parse_storage_size(pvc_request)
    pv_bytes = parse_storage_size(pv_capacity)

    return pv_bytes >= pvc_bytes


def access_modes_match(pvc: dict[str, Any], pv: dict[str, Any]) -> bool:
    """Check if PV access modes satisfy PVC."""
    pvc_modes = set(pvc.get("spec", {}).get("accessModes", []))
    pv_modes = set(pv.get("spec", {}).get("accessModes", []))

    # PVC modes must be a subset of PV modes
    return pvc_modes.issubset(pv_modes)


def storage_class_matches(pvc: dict[str, Any], pv: dict[str, Any]) -> bool:
    """Check if storage class matches."""
    pvc_class = pvc.get("spec", {}).get("storageClassName", "")
    pv_class = pv.get("spec", {}).get("storageClassName", "")

    # Empty class means no specific class
    if not pvc_class:
        return True
    return pvc_class == pv_class


def find_matching_pvs(
    pvc: dict[str, Any],
    pvs: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Find PVs that could satisfy a PVC."""
    matches = []

    for pv in pvs:
        if not pv_is_available(pv):
            continue
        if not capacity_matches(pvc, pv):
            continue
        if not access_modes_match(pvc, pv):
            continue
        if not storage_class_matches(pvc, pv):
            continue
        matches.append(pv)

    return matches


def diagnose_pvc(
    pvc: dict[str, Any],
    pvs: list[dict[str, Any]],
    storage_classes: list[dict[str, Any]]
) -> dict[str, Any]:
    """Diagnose why a PVC is pending."""
    name = pvc.get("metadata", {}).get("name", "unknown")
    namespace = pvc.get("metadata", {}).get("namespace", "default")
    status = get_pvc_status(pvc)

    if status == "Bound":
        return {
            "pvc": f"{namespace}/{name}",
            "issue": "none",
            "detail": "PVC is bound",
        }

    spec = pvc.get("spec", {})
    pvc_class = spec.get("storageClassName", "")
    pvc_size = spec.get("resources", {}).get("requests", {}).get("storage", "")
    pvc_modes = spec.get("accessModes", [])

    # Check storage class exists
    if pvc_class:
        sc_names = [sc.get("metadata", {}).get("name") for sc in storage_classes]
        if pvc_class not in sc_names:
            return {
                "pvc": f"{namespace}/{name}",
                "issue": "storage_class_not_found",
                "detail": f"StorageClass '{pvc_class}' not found",
                "storage_class": pvc_class,
                "available_classes": sc_names,
            }

    # Check for matching PVs
    matches = find_matching_pvs(pvc, pvs)
    if not matches:
        # Try to find why no match
        reasons = []

        for pv in pvs:
            pv_name = pv.get("metadata", {}).get("name", "")
            pv_status = pv.get("status", {}).get("phase", "")

            if pv_status != "Available":
                reasons.append(f"PV {pv_name}: status is {pv_status}, not Available")
                continue
            if not capacity_matches(pvc, pv):
                pv_cap = pv.get("spec", {}).get("capacity", {}).get("storage", "")
                reasons.append(f"PV {pv_name}: capacity {pv_cap} < requested {pvc_size}")
                continue
            if not access_modes_match(pvc, pv):
                pv_modes = pv.get("spec", {}).get("accessModes", [])
                reasons.append(f"PV {pv_name}: access modes {pv_modes} don't include {pvc_modes}")
                continue
            if not storage_class_matches(pvc, pv):
                pv_class = pv.get("spec", {}).get("storageClassName", "")
                reasons.append(f"PV {pv_name}: storageClass {pv_class} != {pvc_class}")

        return {
            "pvc": f"{namespace}/{name}",
            "issue": "no_matching_pv",
            "detail": "No available PV matches the PVC requirements",
            "request": {
                "storage": pvc_size,
                "accessModes": pvc_modes,
                "storageClassName": pvc_class,
            },
            "rejection_reasons": reasons,
        }

    return {
        "pvc": f"{namespace}/{name}",
        "issue": "unknown",
        "detail": "PVC is Pending but matching PVs exist",
        "matching_pvs": [pv.get("metadata", {}).get("name") for pv in matches],
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "no_matching_pv":
        recs.extend([
            "Create a PersistentVolume matching the PVC requirements",
            "Or install a StorageClass with dynamic provisioning",
            "kubectl get pv -o wide  # Check available PVs",
            "kubectl get sc          # Check StorageClasses",
        ])

    elif issue == "storage_class_not_found":
        sc = diagnosis.get("storage_class", "")
        available = diagnosis.get("available_classes", [])
        recs.extend([
            f"StorageClass '{sc}' does not exist",
            f"Available classes: {available}",
            "Fix: Use an existing class or create the missing one",
            "kubectl get sc  # List StorageClasses",
        ])

    elif issue == "none":
        recs.append("PVC is bound - no action needed")

    else:
        recs.extend([
            "kubectl describe pvc <name>  # Check events",
            "kubectl get pv -o wide       # Check PV status",
            "kubectl get events -n <ns>   # Check provisioning events",
        ])

    return recs


def analyze_pvc(
    pvc: dict[str, Any],
    pvs: list[dict[str, Any]],
    storage_classes: list[dict[str, Any]]
) -> dict[str, Any]:
    """Full PVC analysis."""
    diagnosis = diagnose_pvc(pvc, pvs, storage_classes)
    diagnosis["recommendations"] = get_recommendations(diagnosis)
    return diagnosis


def main():
    """Run PVC analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Troubleshoot PVC binding")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("files", nargs="*", help="YAML files")
    args = parser.parse_args()

    pvcs = []
    pvs = []
    storage_classes = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc:
                        kind = doc.get("kind", "")
                        if kind == "PersistentVolumeClaim":
                            pvcs.append(doc)
                        elif kind == "PersistentVolume":
                            pvs.append(doc)
                        elif kind == "StorageClass":
                            storage_classes.append(doc)

    if not pvcs:
        print("No PVCs found")
        sys.exit(0)

    results = []
    for pvc in pvcs:
        diagnosis = analyze_pvc(pvc, pvs, storage_classes)
        results.append(diagnosis)

    if args.json:
        print(json.dumps({"diagnoses": results}, indent=2))
    else:
        for diag in results:
            print(f"PVC: {diag['pvc']}")
            print(f"  Issue: {diag['issue']}")
            print(f"  Detail: {diag.get('detail', 'N/A')}")
            print("  Recommendations:")
            for rec in diag.get("recommendations", []):
                print(f"    - {rec}")
            print()

    sys.exit(0)


if __name__ == "__main__":
    main()
