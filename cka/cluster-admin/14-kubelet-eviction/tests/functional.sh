#!/usr/bin/env bash
# Functional for B92: the learner's path. Fix the bad file step by step until it passes. Uses a scratch copy.
# Status: run on the work Mac (the file only; no kubelet reads it).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
S="$(mktemp -d "${TMPDIR:-/tmp}/evict.XXXXXX")"
trap 'rm -rf "$S"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
cp "$HERE/fake/bad.yaml" "$S/k.yaml"
run() { python3 "$HERE/evict_cfg.py" "$S/k.yaml" "$@" || true; }
run | grep -q soft-no-grace || fail "step 0 should show the error"
# step 1: add the missing grace period for memory
printf '  memory.available: 1m\n' >> "$S/k.yaml"
run | grep -q 'error soft-no-grace' && fail "step 1: the grace error should be gone"
# step 2: reservations
printf 'kubeReserved: {memory: 500Mi}\nsystemReserved: {memory: 500Mi}\n' >> "$S/k.yaml"
run | grep -q no-reserved && fail "step 2: no-reserved should be gone"
run --memory 16Gi | grep -q 'allocatable' || fail "allocatable line missing"
echo "PASS: bad file improves step by step (the typo and hard-off warnings stay for you to fix)"
