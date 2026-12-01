#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"

kc delete ns cka-net-05 cka-net-05-frontend cka-net-05-other --ignore-not-found
