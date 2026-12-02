#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; echo "=== Tests ===" && python3 sa_troubleshooter.py >/dev/null && echo "PASS"
