#!/usr/bin/env bash
# Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
kc delete ns lnx-deep-04 --ignore-not-found --wait=false
rm -f "$(dirname "$0")/answer.txt"
