#!/usr/bin/env bash
# Static Retain PV, used once and released, so it holds data but refuses new claims. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-02
NODE="${PV_NODE:-cka-worker}"

ensure_ns "$NS"
kc apply -f - <<EOF
apiVersion: v1
kind: PersistentVolume
metadata:
  name: pv-logs
spec:
  capacity:
    storage: 1Gi
  accessModes: ["ReadWriteOnce"]
  persistentVolumeReclaimPolicy: Retain
  storageClassName: ""
  hostPath:
    path: /tmp/cka-st-02
    type: DirectoryOrCreate
  nodeAffinity:
    required:
      nodeSelectorTerms:
        - matchExpressions:
            - key: kubernetes.io/hostname
              operator: In
              values: ["${NODE}"]
EOF
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: logs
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
  name: writer
spec:
  restartPolicy: Never
  containers:
    - name: writer
      image: busybox:1.36.1
      command: ["sh", "-c", "echo keep-me > /data/marker"]
      volumeMounts:
        - name: data
          mountPath: /data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: logs
EOF
kc -n "$NS" wait --for=jsonpath='{.status.phase}'=Succeeded pod/writer --timeout=120s
kc -n "$NS" delete pod writer --wait=true
kc -n "$NS" delete pvc logs --wait=true
kc get pv pv-logs
echo "Task: pv-logs is Released and still holds data. Bind it to a new claim logs2 in $NS and read /data/marker from a pod named reader."
