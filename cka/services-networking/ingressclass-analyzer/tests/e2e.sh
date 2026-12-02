#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 ingressclass_analyzer.py --json | grep -q "debug" && echo "PASS"
