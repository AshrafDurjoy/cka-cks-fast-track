#!/usr/bin/env bash
# Rebuilds the lab from scratch and times it. This is the step 1 "done when" check.
# Usage: labs/lab-rebuild.sh [--name cka]
# Status: not run
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
name=cka
if [[ "${1:-}" == "--name" ]]; then
  name=$2
fi

start=$SECONDS
"$here/lab-down.sh" --name "$name"
"$here/lab-up.sh" --name "$name"

ready=$(kubectl --context "kind-$name" get nodes --no-headers | grep -c ' Ready ')
if [[ "$ready" -ne 3 ]]; then
  echo "FAIL: expected 3 Ready nodes, got $ready" >&2
  exit 1
fi
echo "PASS: rebuilt kind-$name with 3 Ready nodes in $((SECONDS - start))s"
