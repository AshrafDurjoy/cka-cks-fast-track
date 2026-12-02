#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 volumesnapshot_analyzer.py --json | grep -q "debug" && echo "PASS"
