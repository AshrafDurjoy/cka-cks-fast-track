#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 resource_calculator.py >/dev/null && echo "PASS"
