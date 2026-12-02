#!/usr/bin/env bash
# Copy a pod's cgroup v2 memory files into a folder so memstat.py can read them: snapshot.sh <pod> <folder> [namespace].
# Needs a pod whose container sees its own cgroup at /sys/fs/cgroup (cgroup v2 with a cgroup namespace; from memory, not
# checked). Status: not run.
set -euo pipefail
POD="${1:?pod}"
OUT="${2:?folder}"
NS="${3:-lnx-deep-07}"
CTX="${KUBE_CONTEXT:-kind-cka}"
mkdir -p "$OUT"
for f in memory.current memory.max memory.high memory.stat memory.events; do
  kubectl --context "$CTX" -n "$NS" exec "$POD" -- cat "/sys/fs/cgroup/$f" > "$OUT/$f"
done
echo "saved the memory files of $POD in $OUT"
