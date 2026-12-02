#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."
echo "=== Functional test ===" && result=$(python3 -c "import job_cronjob_troubleshooter as m; print(m.analyze_job_status({'succeeded':1})['status'])") && [ "$result" = "succeeded" ] && echo "PASS"
