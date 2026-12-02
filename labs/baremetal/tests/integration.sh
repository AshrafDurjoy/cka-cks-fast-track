#!/usr/bin/env bash
# Integration test: the parts work together on the bm cluster. 3 nodes Ready, CoreDNS Ready,
# flannel on every node, a PVC binds through local-path, MetalLB controller up. Status: not run.
set -euo pipefail
k() { kubectl --context "${CTX:-bm}" "$@"; }
fail() { echo "FAIL: $*" >&2; exit 1; }

[[ "$(k get nodes --no-headers | grep -c ' Ready ')" == "3" ]] || fail "not all 3 nodes are Ready"
k -n kube-system rollout status deploy/coredns --timeout=120s >/dev/null || fail "CoreDNS not Ready"
ds="$(k -n kube-flannel get ds kube-flannel-ds -o jsonpath='{.status.numberReady}')"
[[ "$ds" == "3" ]] || fail "flannel ready on $ds of 3 nodes"
k -n metallb-system rollout status deploy/controller --timeout=120s >/dev/null || fail "MetalLB controller not Ready"
k create ns bm-it --dry-run=client -o yaml | k apply -f - >/dev/null
k -n bm-it apply -f - >/dev/null <<'EOF'
apiVersion: v1
kind: PersistentVolumeClaim
metadata: {name: data}
spec:
  accessModes: [ReadWriteOnce]
  storageClassName: local-path
  resources: {requests: {storage: 1Gi}}
---
apiVersion: v1
kind: Pod
metadata: {name: writer}
spec:
  containers:
    - name: w
      image: busybox:1.36.1
      command: ["sh", "-c", "echo ok > /data/f && sleep 3600"]
      volumeMounts: [{name: d, mountPath: /data}]
  volumes: [{name: d, persistentVolumeClaim: {claimName: data}}]
EOF
k -n bm-it wait --for=condition=Ready pod/writer --timeout=120s >/dev/null || fail "PVC pod not Ready"
[[ "$(k -n bm-it get pvc data -o jsonpath='{.status.phase}')" == "Bound" ]] || fail "PVC not Bound"
k delete ns bm-it --wait=false >/dev/null
echo "PASS: nodes, DNS, CNI, storage and MetalLB work together"
