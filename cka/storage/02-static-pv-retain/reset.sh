#!/usr/bin/env bash
# Deletes the namespace, the PV, and the marker file on the node. Cluster scope. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NODE="${PV_NODE:-cka-worker}"

kc delete ns cka-st-02 --ignore-not-found
kc delete pv pv-logs --ignore-not-found
docker exec "$NODE" rm -f /tmp/cka-st-02/marker 2>/dev/null || true
