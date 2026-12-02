#!/usr/bin/env bash
# Removes lab/. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ -d "$HERE/lab" ]]; then rm -r "$HERE/lab"; fi
echo "lab/ removed"
