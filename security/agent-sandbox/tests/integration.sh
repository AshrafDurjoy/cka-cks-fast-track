#!/usr/bin/env bash
# Integration for B58: checker passes the lab manifests and rejects the bad example, unit tests pass,
# install refuses unpinned versions. No cluster. Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_check.py" >/dev/null 2>&1 || fail "unit tests"
python3 "$HERE/check_sandbox.py" "$HERE"/manifests/*.yaml >/dev/null || fail "lab manifests fail the checker"
if python3 "$HERE/check_sandbox.py" "$HERE/examples/bad-sandbox.yaml" >/dev/null; then fail "bad example passed"; fi
if KIND_CLUSTER=none "$HERE/install.sh" >/dev/null 2>&1; then fail "install.sh ran unpinned"; fi
echo "PASS: checker, manifests, bad example and install guard agree"
