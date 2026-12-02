#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."
echo "=== Integration test ===" && python3 job_cronjob_troubleshooter.py >/dev/null && echo "PASS"
