#!/usr/bin/env bash
# Empty namespace; the task builds a StorageClass, a PVC and a pod. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-01

ensure_ns "$NS"
kc get storageclass
cat <<EOF
Task:
1. StorageClass fast: same provisioner as the default class, reclaimPolicy Retain,
   volumeBindingMode WaitForFirstConsumer, allowVolumeExpansion true. Not the default class.
2. In $NS: PVC data, 1Gi, ReadWriteOnce, class fast.
3. Pod writer (busybox:1.36.1) mounts data at /data and writes the word hello to /data/hello, then sleeps.
EOF
