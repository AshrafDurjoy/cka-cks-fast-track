#!/usr/bin/env bash
# Deletes the scenario namespace (policies go with it). Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
kc delete ns cka-ts-13 --ignore-not-found
