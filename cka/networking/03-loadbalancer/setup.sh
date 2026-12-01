#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-03
METALLB_VERSION=v0.14.9

kc apply -f "https://raw.githubusercontent.com/metallb/metallb/${METALLB_VERSION}/config/manifests/metallb-native.yaml"
kc -n metallb-system rollout status deploy/controller --timeout=180s
kc -n metallb-system rollout status ds/speaker --timeout=180s

range=${LB_RANGE:-}
if [[ -z "$range" ]]; then
  subnet=$(docker network inspect kind -f '{{range .IPAM.Config}}{{.Subnet}} {{end}}' | tr ' ' '\n' | grep -v ':' | grep . | head -1)
  prefix=$(cut -d. -f1-2 <<<"$subnet")
  range="${prefix}.255.200-${prefix}.255.250"
fi
echo "MetalLB pool: $range"

apply_pool() {
  kc apply -f - <<YAML
apiVersion: metallb.io/v1beta1
kind: IPAddressPool
metadata:
  name: kind-pool
  namespace: metallb-system
spec:
  addresses:
    - ${range}
---
apiVersion: metallb.io/v1beta1
kind: L2Advertisement
metadata:
  name: kind-l2
  namespace: metallb-system
spec:
  ipAddressPools:
    - kind-pool
YAML
}
# The MetalLB webhook takes a few seconds to accept requests after the pods are ready.
wait_for 120 apply_pool || fail "could not create MetalLB pool"

ensure_ns "$NS"
kc -n "$NS" apply -f - <<YAML
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop
spec:
  replicas: 2
  selector:
    matchLabels:
      app: shop
  template:
    metadata:
      labels:
        app: shop
    spec:
      containers:
        - name: echo
          image: hashicorp/http-echo:1.0.0
          args: ["-text=lb-ok", "-listen=:5678"]
          ports:
            - containerPort: 5678
---
apiVersion: v1
kind: Pod
metadata:
  name: client
spec:
  containers:
    - name: curl
      image: curlimages/curl:8.11.1
      command: ["sleep", "86400"]
YAML
kc -n "$NS" rollout status deploy/shop --timeout=180s
kc -n "$NS" wait --for=condition=Ready pod/client --timeout=120s
echo "Setup done. Create LoadBalancer service shop-lb."
