#!/usr/bin/env bash
# Deletes the namespace and the answer file. The audit log keeps the history, as it should. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
kc delete ns cks-rt-01 --ignore-not-found
rm -f "$HERE/answer.txt"
