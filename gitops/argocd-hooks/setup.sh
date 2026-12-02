#!/usr/bin/env bash
# Copies the planted-fault tree into lab/ for you to fix. No cluster needed. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LAB="$HERE/lab"
if [[ -d "$LAB" ]]; then rm -r "$LAB"; fi
cp -R "$HERE/fake/broken" "$LAB"
echo "Fix the files in $LAB until this prints no problems:"
echo "  python3 $HERE/argo_check.py $LAB"
echo "Rules: keep the Deployment, keep the migration (as a PreSync hook), keep auto-sync (automated) on the Application."
