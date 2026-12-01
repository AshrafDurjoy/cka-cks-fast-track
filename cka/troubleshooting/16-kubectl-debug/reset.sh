#!/usr/bin/env bash
# Removes the lab namespace and the answer file. Status: not run.
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
kc delete ns cka-ts-16 --ignore-not-found
rm -f "$(dirname "$0")/answer.txt"
