#!/usr/bin/env bash
# Removes the lab namespace and uncordons every node. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
kc delete ns cka-adm-10 --ignore-not-found
for n in $(kc get nodes -o name); do kc uncordon "$n" >/dev/null; done
