#!/usr/bin/env bash
# End to end: unit tests, then (after the release workflow has run once) integration with cosign and the
# Kyverno CLI, then the functional and performance check on kind. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$HERE/tests/test_policy.py"
"$HERE/tests/integration.sh"
"$HERE/verify.sh"
echo "e2e: PASS"
