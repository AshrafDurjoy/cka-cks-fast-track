#!/usr/bin/env bash
# Integration for B59: the APF scenario's scripts lint and its YAML tests pass, the Go backoff package
# builds, vets and passes, and the etcd notes keep their checked/not-checked markers. No cluster.
# Status: run on the build laptop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
fail() { echo "FAIL: $*" >&2; exit 1; }
trap 'find cka -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT

shellcheck -x cka/cluster-admin/09-api-priority-fairness/*.sh || fail "shellcheck"
python3 cka/cluster-admin/tests/test_apf.py >/dev/null 2>&1 || fail "APF YAML tests"
( cd tools/go/backoff && [[ -z "$(gofmt -l .)" ]] && GOTOOLCHAIN=local GOPROXY=off go vet ./... \
  && GOTOOLCHAIN=local GOPROXY=off go test ./... >/dev/null ) || fail "go backoff"
grep -q "(checked)" docs/etcd-performance.md || fail "etcd notes lost the checked marker"
grep -q "not checked" docs/etcd-performance.md || fail "etcd notes lost the not-checked marker"
echo "PASS: APF scenario, backoff client and etcd notes check out"
