#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 psa_analyzer.py --json | grep -q "levels" && echo "PASS"
