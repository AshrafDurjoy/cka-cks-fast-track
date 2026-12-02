#!/usr/bin/env python3
"""Resource Calculator. Status: not run"""
from __future__ import annotations
import json, sys, re

def parse_cpu(value: str) -> int:
    if value.endswith("m"): return int(value[:-1])
    return int(float(value) * 1000)

def parse_memory(value: str) -> int:
    units = {"Ki": 1024, "Mi": 1024**2, "Gi": 1024**3}
    for suffix, mult in units.items():
        if value.endswith(suffix): return int(value[:-len(suffix)]) * mult
    return int(value)

def calculate_total_requests(pods: list) -> dict:
    total_cpu, total_mem = 0, 0
    for pod in pods:
        for c in pod.get("spec", {}).get("containers", []):
            req = c.get("resources", {}).get("requests", {})
            if "cpu" in req: total_cpu += parse_cpu(req["cpu"])
            if "memory" in req: total_mem += parse_memory(req["memory"])
    return {"cpu": total_cpu, "memory": total_mem}

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = {"examples": {"500m": "500 millicores", "2": "2000 millicores", "512Mi": "512 MiB"}}
    print(json.dumps(result, indent=2) if args.json else "Resource Calculator\n500m = 500 millicores\n2 = 2000 millicores")
    sys.exit(0)

if __name__ == "__main__": main()
