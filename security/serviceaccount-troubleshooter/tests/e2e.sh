#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 sa_troubleshooter.py --json | grep -q "token_path" && echo "PASS"
