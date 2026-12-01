#!/usr/bin/env bash
# Deletes the namespace. StatefulSet PVCs are not deleted with the StatefulSet, but go with the namespace. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
kc delete ns cka-st-04 --ignore-not-found
