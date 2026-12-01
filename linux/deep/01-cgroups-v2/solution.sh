#!/usr/bin/env bash
# Read the limits from the container's own cgroup v2 files. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-01
ANS="$(dirname "$0")/answer.txt"

# The cgroup namespace makes the container's cgroup look like the root, so the files are at /sys/fs/cgroup.
kc -n "$NS" exec capped -- cat /sys/fs/cgroup/memory.max > "$ANS"
kc -n "$NS" exec capped -- cat /sys/fs/cgroup/cpu.max >> "$ANS"
cat "$ANS"
# Same files from the node, via the full path:
#   docker exec cka-worker sh -c 'cat /sys/fs/cgroup/kubepods.slice/kubepods-burstable.slice/*/memory.max'
