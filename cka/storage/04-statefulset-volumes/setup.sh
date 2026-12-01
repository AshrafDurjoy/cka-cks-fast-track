#!/usr/bin/env bash
# Empty namespace; the task builds a StatefulSet with per-replica volumes. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-04

ensure_ns "$NS"
cat <<EOF
Task in $NS:
- Headless Service db (clusterIP: None, port 80, selector app=db).
- StatefulSet db, serviceName db, 2 replicas, image busybox:1.36.1.
- Each replica gets its own 1Gi ReadWriteOnce volume named data (volumeClaimTemplates, default class) at /data.
- Command: write the pod's hostname to /data/id, then sleep.
EOF
