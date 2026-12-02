#!/usr/bin/env bash
# Removes the lab namespace. Status: not run.
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
kc delete ns lnx-deep-07 --ignore-not-found
