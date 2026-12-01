#!/usr/bin/env bash
# A pod that opens a file in a tight loop. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-04

ensure_ns "$NS"
kc -n "$NS" run noisy --image=busybox:1.36.1 --restart=Never -- sh -c 'while :; do cat /etc/hostname >/dev/null; done'
kc -n "$NS" wait --for=condition=Ready pod/noisy --timeout=60s >/dev/null
echo "Task: something on cka-worker is hammering the filesystem. Find the process name with eBPF, write it to $(dirname "$0")/answer.txt"
