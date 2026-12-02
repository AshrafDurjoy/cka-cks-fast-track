#!/usr/bin/env bash
# Replaces lab/ with the fixed tree. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LAB="$HERE/lab"
if [[ -d "$LAB" ]]; then rm -r "$LAB"; fi
cp -R "$HERE/fake/fixed" "$LAB"
echo "lab/ now holds the fixed tree"
