#!/usr/bin/env bash
# Deletes the lesson namespace and the saved proof. Leaves the monitoring stack. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../lib/common.sh
source "$(dirname "$0")/../../lib/common.sh"
kc delete ns obs-01 --ignore-not-found
rm -f "$(dirname "$0")/alert-fired.txt"
