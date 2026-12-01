#!/usr/bin/env bash
# A pod that burns CPU hashing zeros. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-05

ensure_ns "$NS"
kc -n "$NS" run hot --image=busybox:1.36.1 --restart=Never -- md5sum /dev/zero
kc -n "$NS" wait --for=condition=Ready pod/hot --timeout=60s >/dev/null
mkdir -p "$(dirname "$0")/work"
echo "Task: cka-worker CPU is pegged. Find the process with perf, write its name to answer.txt, save a flame graph to work/flame.svg"
