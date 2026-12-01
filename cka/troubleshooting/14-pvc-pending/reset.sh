#!/usr/bin/env bash
# Deletes the scenario namespace. The dynamically provisioned PV is removed by its Delete reclaim policy. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
kc delete ns cka-ts-14 --ignore-not-found
