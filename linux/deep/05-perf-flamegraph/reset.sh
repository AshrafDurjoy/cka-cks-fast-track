#!/usr/bin/env bash
# Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
kc delete ns lnx-deep-05 --ignore-not-found --wait=false
rm -rf "$(dirname "$0")/work" "$(dirname "$0")/answer.txt"
