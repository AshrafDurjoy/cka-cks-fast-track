#!/usr/bin/env bash
# End to end for B79: integration, functional, then (only when kubectl reaches a cluster) a server side dry run of the fixed
# tree's manifests, which is where a bad field would show up. Argo CD itself is not started here. Status: the first two parts run
# on the work Mac; the dry run is not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
"$HERE/tests/integration.sh"
"$HERE/tests/functional.sh"
if command -v kubectl >/dev/null 2>&1 && kubectl --request-timeout=5s version >/dev/null 2>&1; then
  kubectl apply --dry-run=server -R -f "$HERE/fake/fixed/manifests" >/dev/null
  echo "server dry run: ran"
else
  echo "server dry run: skipped (no cluster reachable)"
fi
echo "PASS: Argo CD hooks lab end to end"
