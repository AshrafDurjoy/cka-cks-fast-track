#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."
echo "=== E2E test ===" && python3 job_cronjob_troubleshooter.py --json | grep -q '"job_states"' && echo "PASS"
