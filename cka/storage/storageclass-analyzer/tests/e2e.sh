#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 storageclass_analyzer.py --json | grep -q "reclaim" && echo "PASS"
