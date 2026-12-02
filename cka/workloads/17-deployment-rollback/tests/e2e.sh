#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; echo "=== E2E ===" && python3 deployment_rollback.py --json | grep -q "debug_commands" && echo "PASS"
