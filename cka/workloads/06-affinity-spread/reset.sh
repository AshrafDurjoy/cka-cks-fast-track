#!/usr/bin/env bash
# Removes the tier label and the namespace. Touches a node. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
CACHE_NODE="${CACHE_NODE:-cka-worker}"

kc label node "$CACHE_NODE" tier- >/dev/null 2>&1 || true
kc delete ns cka-wl-06 --ignore-not-found
