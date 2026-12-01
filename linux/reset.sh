#!/usr/bin/env bash
# Deletes the lesson namespace and any node debug pods left behind. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../lib/common.sh
source "$HERE/../lib/common.sh"

kc delete ns lnx-01 --ignore-not-found
for p in $(kc get pods -n default -o name 2>/dev/null | grep node-debugger || true); do
  kc -n default delete "$p" --ignore-not-found
done
