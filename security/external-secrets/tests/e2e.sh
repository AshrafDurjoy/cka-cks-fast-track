#!/usr/bin/env bash
# E2E test: runs the checker on fixture files
set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== E2E test: eso_check.py on fixtures ==="

python3 eso_check.py tests/fixtures/broken-es.yaml tests/fixtures/good-es.yaml || true

if ! python3 eso_check.py tests/fixtures/good-es.yaml; then
    echo "FAIL: good ExternalSecret should exit 0"
    exit 1
fi

echo ""
echo "PASS: E2E test complete"
