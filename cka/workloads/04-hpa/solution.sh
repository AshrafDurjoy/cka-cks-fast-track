#!/usr/bin/env bash
# Reference solution: kubectl autoscale creates an autoscaling/v2 HPA. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-04

kc -n "$NS" autoscale deploy cpu-app --min=1 --max=5 --cpu-percent=50
kc -n "$NS" get hpa cpu-app -o yaml
