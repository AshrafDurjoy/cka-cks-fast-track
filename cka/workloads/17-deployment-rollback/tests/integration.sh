#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; echo "=== Integration ===" && python3 deployment_rollback.py >/dev/null && echo "PASS"
