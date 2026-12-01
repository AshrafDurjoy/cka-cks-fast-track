#!/usr/bin/env bash
# Integration for B92: unit suite, good fixture passes with the expected allocatable number, bad fixture fails with each expected code,
# and the configz JSON wrapper is read. No cluster, no kubelet.
# Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_evict_cfg.py" >/dev/null 2>&1 || fail "unit tests"
good="$(python3 "$HERE/evict_cfg.py" "$HERE/fake/good.yaml" --memory 16Gi)" || fail "good fixture should exit 0"
grep -q 'allocatable 15,184Mi' <<<"$good" || fail "allocatable should be 15,184Mi (16384 - 500 - 500 - 200)"
bad="$(python3 "$HERE/evict_cfg.py" "$HERE/fake/bad.yaml" || true)"
for code in unknown-signal soft-no-grace grace-no-soft hard-off soft-below-hard no-reserved; do
  grep -q "$code" <<<"$bad" || fail "bad fixture should show $code"
done
if python3 "$HERE/evict_cfg.py" "$HERE/fake/bad.yaml" >/dev/null; then fail "bad fixture should exit 1"; fi
python3 "$HERE/evict_cfg.py" "$HERE/fake/configz.json" --memory 8Gi | grep -q 'allocatable 6,044Mi' || fail "configz wrapper"
echo "PASS: unit tests, fixtures and the configz wrapper"
