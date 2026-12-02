#!/usr/bin/env python3
"""
Checkpoint/restore estimator for inference cold start.

Estimates checkpoint size, restore time, and break-even replica count
for NVIDIA Dynamo Snapshot style checkpoint/restore vs cold start.

Sources (snippets, not opened):
- NVIDIA Dynamo Snapshot: CRIU + cuda-checkpoint with quiesce hooks
- KV cache release shrinks checkpoint dramatically (190 GB to 6 GB on 0.6B model)
- EKS NVRx: 10-17s GPU fault recovery
- Cold start for inference on Kubernetes: 3-8 minutes typical

Status: not run (needs GPU for real checkpoint/restore)
"""

from __future__ import annotations

import math
import re
from typing import Any


def checkpoint_size(gpu_mem_gb: float, kv_cache_gb: float) -> float:
    """
    Estimate checkpoint size in GB.

    Args:
        gpu_mem_gb: Total GPU memory used (model weights + activations + KV cache)
        kv_cache_gb: KV cache size that can be released before checkpoint

    Returns:
        Checkpoint size in GB (GPU memory minus releasable KV cache)

    The key insight from Dynamo Snapshot: releasing KV cache via CUDA Virtual
    Memory Management before checkpoint dramatically reduces artifact size.
    """
    if kv_cache_gb > gpu_mem_gb:
        raise ValueError(
            f"KV cache ({kv_cache_gb} GB) cannot exceed GPU memory ({gpu_mem_gb} GB)"
        )
    return gpu_mem_gb - kv_cache_gb


def restore_time(
    checkpoint_gb: float, bandwidth_gbps: float, overhead_factor: float = 1.2
) -> float:
    """
    Estimate restore time in seconds.

    Args:
        checkpoint_gb: Checkpoint size in GB
        bandwidth_gbps: Storage bandwidth in GB/s (6 for gp3, 25 for striped NVMe)
        overhead_factor: Multiplier for CRIU/memfd overhead (1.0-1.5 typical)

    Returns:
        Restore time in seconds

    Dynamo Snapshot with Linux native AIO and parallel memfd restore achieves
    up to 7.9x speedup over upstream CRIU. Speed-of-light restore approaches
    storage bandwidth limits.
    """
    if bandwidth_gbps <= 0:
        raise ValueError("Bandwidth must be positive")
    base_time = checkpoint_gb / bandwidth_gbps
    return base_time * overhead_factor


def cold_start_time(
    image_gb: float, pull_bandwidth_mbps: float, load_time_s: float
) -> float:
    """
    Estimate cold start time in seconds.

    Args:
        image_gb: Container image size in GB (0 if cached)
        pull_bandwidth_mbps: Image pull bandwidth in MB/s
        load_time_s: Model loading time (weights to GPU)

    Returns:
        Total cold start time in seconds

    Cold start = image pull + model load. Typical values:
    - Pull: 30-100 GB images at 100-500 MB/s = 60-1000s
    - Load: 30-120s depending on model size and storage
    """
    if pull_bandwidth_mbps > 0 and image_gb > 0:
        pull_time = (image_gb * 1024) / pull_bandwidth_mbps
    else:
        pull_time = 0.0
    return pull_time + load_time_s


def breakeven_replicas(
    restore_time_s: float, cold_start_s: float, checkpoint_overhead_s: float
) -> int | None:
    """
    Calculate break-even replica count where checkpoint/restore wins.

    Args:
        restore_time_s: Time to restore one replica from checkpoint
        cold_start_s: Time to cold start one replica
        checkpoint_overhead_s: One-time cost to create checkpoint

    Returns:
        Minimum replicas where checkpoint wins, or None if never worth it

    Total time comparison:
    - Cold start N replicas: cold_start_s * N
    - Checkpoint + restore N: checkpoint_overhead_s + restore_time_s * N

    Break-even: checkpoint_overhead_s + restore_time_s * N < cold_start_s * N
    => checkpoint_overhead_s < (cold_start_s - restore_time_s) * N
    => N > checkpoint_overhead_s / (cold_start_s - restore_time_s)
    """
    if restore_time_s >= cold_start_s:
        # Restore slower than cold start, never worth it
        return None

    savings_per_replica = cold_start_s - restore_time_s
    min_replicas = checkpoint_overhead_s / savings_per_replica
    return math.ceil(min_replicas) + 1  # First replica where we save time


def estimate_from_metrics(metrics: str, engine: str) -> dict[str, Any]:
    """
    Parse metrics from vLLM or SGLang /metrics endpoint.

    Args:
        metrics: Raw Prometheus metrics text
        engine: "vllm" or "sglang"

    Returns:
        Dict with gpu_mem_gb, kv_cache_gb, checkpoint_gb

    Note: Real metric names vary by version. These are synthetic for testing.
    """
    if engine not in ("vllm", "sglang"):
        raise ValueError(f"Unknown engine: {engine}. Use 'vllm' or 'sglang'")

    result: dict[str, Any] = {}

    # Parse GPU memory
    if engine == "vllm":
        mem_match = re.search(r"vllm:gpu_memory_bytes[^}]*}\s+([\d.]+)", metrics)
        kv_match = re.search(r"vllm:kv_cache_memory_bytes[^}]*}\s+([\d.]+)", metrics)
    else:  # sglang
        mem_match = re.search(r"sglang:gpu_memory_bytes[^}]*}\s+([\d.]+)", metrics)
        kv_match = re.search(r"sglang:kv_cache_memory_bytes[^}]*}\s+([\d.]+)", metrics)

    if mem_match:
        result["gpu_mem_gb"] = float(mem_match.group(1)) / (1024**3)
    else:
        result["gpu_mem_gb"] = 0.0

    if kv_match:
        result["kv_cache_gb"] = float(kv_match.group(1)) / (1024**3)
    else:
        result["kv_cache_gb"] = 0.0

    # Calculate checkpoint size
    if result["gpu_mem_gb"] >= result["kv_cache_gb"]:
        result["checkpoint_gb"] = checkpoint_size(
            result["gpu_mem_gb"], result["kv_cache_gb"]
        )
    else:
        result["checkpoint_gb"] = result["gpu_mem_gb"]

    return result


def compare_scenarios(
    checkpoint_gb: float,
    restore_bandwidth_gbps: float,
    image_gb: float,
    pull_bandwidth_mbps: float,
    load_time_s: float,
    checkpoint_overhead_s: float = 10.0,
    restore_overhead_factor: float = 1.2,
) -> dict[str, Any]:
    """
    Compare cold start vs checkpoint/restore scenarios.

    Returns:
        Dict with cold_start_s, restore_s, speedup, breakeven_replicas
    """
    cold_start_s = cold_start_time(image_gb, pull_bandwidth_mbps, load_time_s)
    restore_s = restore_time(checkpoint_gb, restore_bandwidth_gbps, restore_overhead_factor)

    if restore_s > 0:
        speedup = cold_start_s / restore_s
    else:
        speedup = float("inf")

    breakeven = breakeven_replicas(restore_s, cold_start_s, checkpoint_overhead_s)

    return {
        "cold_start_s": round(cold_start_s, 2),
        "restore_s": round(restore_s, 2),
        "speedup": round(speedup, 2),
        "breakeven_replicas": breakeven,
        "recommendation": (
            "Use checkpoint/restore"
            if breakeven is not None and breakeven <= 3
            else "Cold start may be simpler"
        ),
    }


if __name__ == "__main__":
    # Example: 7B model on H100
    print("=== Checkpoint/Restore vs Cold Start ===\n")

    # Scenario 1: Small model with gp3 storage
    print("Scenario 1: 7B model on gp3 (6 GB/s)")
    result = compare_scenarios(
        checkpoint_gb=12.0,  # 16 GB GPU - 4 GB KV cache
        restore_bandwidth_gbps=6.0,
        image_gb=25.0,
        pull_bandwidth_mbps=500.0,
        load_time_s=45.0,
    )
    print(f"  Cold start: {result['cold_start_s']}s")
    print(f"  Restore: {result['restore_s']}s")
    print(f"  Speedup: {result['speedup']}x")
    print(f"  Break-even replicas: {result['breakeven_replicas']}")
    print(f"  Recommendation: {result['recommendation']}\n")

    # Scenario 2: Large model with striped NVMe
    print("Scenario 2: 70B model on striped NVMe (25 GB/s)")
    result = compare_scenarios(
        checkpoint_gb=60.0,  # 140 GB GPU - 80 GB KV cache
        restore_bandwidth_gbps=25.0,
        image_gb=120.0,
        pull_bandwidth_mbps=200.0,
        load_time_s=180.0,
    )
    print(f"  Cold start: {result['cold_start_s']}s")
    print(f"  Restore: {result['restore_s']}s")
    print(f"  Speedup: {result['speedup']}x")
    print(f"  Break-even replicas: {result['breakeven_replicas']}")
    print(f"  Recommendation: {result['recommendation']}")
