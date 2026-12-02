#!/usr/bin/env bash
# E2E test: parses fixture metrics and estimates checkpoint
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: parse metrics and estimate ==="

# Test vLLM metrics parsing
result=$(python3 -c "
from pathlib import Path
import ckpt_model

metrics = Path('tests/fixtures/vllm_metrics.txt').read_text()
r = ckpt_model.estimate_from_metrics(metrics, engine='vllm')
print(f'gpu_mem_gb={r[\"gpu_mem_gb\"]:.2f}')
print(f'kv_cache_gb={r[\"kv_cache_gb\"]:.2f}')
print(f'checkpoint_gb={r[\"checkpoint_gb\"]:.2f}')
")
if ! echo "$result" | grep -q "gpu_mem_gb=16.00"; then
    echo "FAIL: expected gpu_mem_gb=16.00"
    echo "Got: $result"
    exit 1
fi
if ! echo "$result" | grep -q "checkpoint_gb=12.00"; then
    echo "FAIL: expected checkpoint_gb=12.00"
    echo "Got: $result"
    exit 1
fi

# Test SGLang metrics parsing
result=$(python3 -c "
from pathlib import Path
import ckpt_model

metrics = Path('tests/fixtures/sglang_metrics.txt').read_text()
r = ckpt_model.estimate_from_metrics(metrics, engine='sglang')
print(f'gpu_mem_gb={r[\"gpu_mem_gb\"]:.2f}')
print(f'checkpoint_gb={r[\"checkpoint_gb\"]:.2f}')
")
if ! echo "$result" | grep -q "gpu_mem_gb=20.00"; then
    echo "FAIL: expected gpu_mem_gb=20.00"
    echo "Got: $result"
    exit 1
fi

# Test full pipeline: metrics -> estimate -> compare
result=$(python3 -c "
from pathlib import Path
import ckpt_model

metrics = Path('tests/fixtures/vllm_metrics.txt').read_text()
est = ckpt_model.estimate_from_metrics(metrics, engine='vllm')
r = ckpt_model.compare_scenarios(
    checkpoint_gb=est['checkpoint_gb'],
    restore_bandwidth_gbps=6.0,
    image_gb=25.0,
    pull_bandwidth_mbps=500.0,
    load_time_s=45.0,
)
print(f'speedup={r[\"speedup\"]:.1f}x')
print(f'breakeven={r[\"breakeven_replicas\"]}')
")
if ! echo "$result" | grep -qE "speedup=[0-9]+\.[0-9]x"; then
    echo "FAIL: expected speedup output"
    echo "Got: $result"
    exit 1
fi

echo "PASS: full pipeline works"
