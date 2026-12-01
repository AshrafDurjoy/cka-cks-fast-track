#!/usr/bin/env bash
# Count openat calls per process for 5 seconds on the node. Status: not run.
# Needs a privileged debug pod with bpftrace; whether the Colima kernel exposes the tracepoints is not checked.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NODE="${NODE:-cka-worker}"
ANS="$(dirname "$0")/answer.txt"

kc debug "node/$NODE" --profile=sysadmin --image=quay.io/iovisor/bpftrace:v0.21.2 -q -it -- \
  bpftrace -e 'tracepoint:syscalls:sys_enter_openat { @[comm] = count(); } interval:s:5 { exit(); }'
echo "Read the biggest count above and write its name to $ANS, for example: echo cat > $ANS"
