#!/usr/bin/env bash
# Reference solution: clear the stale claimRef, then bind a new claim to the PV by name. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-02

kc get pv pv-logs -o jsonpath='{.status.phase} {.spec.claimRef.name}{"\n"}'
kc patch pv pv-logs --type=json -p '[{"op":"remove","path":"/spec/claimRef"}]'
kc get pv pv-logs                                    # Available
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: logs2
spec:
  storageClassName: ""
  volumeName: pv-logs
  accessModes: ["ReadWriteOnce"]
  resources:
    requests:
      storage: 1Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: reader
spec:
  containers:
    - name: reader
      image: busybox:1.36.1
      command: ["sleep", "infinity"]
      volumeMounts:
        - name: data
          mountPath: /data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: logs2
EOF
kc -n "$NS" wait --for=condition=Ready pod/reader --timeout=120s
kc -n "$NS" exec reader -- cat /data/marker
