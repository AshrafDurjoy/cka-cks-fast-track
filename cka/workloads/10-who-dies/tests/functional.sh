#!/usr/bin/env bash
# Functional for B89 on the M1: check the oom_score_adj formula against a real kubelet and kernel. Creates three pods (Guaranteed,
# Burstable with a 128Mi request, BestEffort) on kind cluster cka, reads /proc/1/oom_score_adj inside each, and compares with who_dies.py using
# the node's memory capacity. The formula in who_dies.py is from memory, so this is where it gets checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cka}"
NS=cka-wl-10
fail() { echo "FAIL: $1" >&2; exit 1; }
k() { kubectl --context "$KUBE_CONTEXT" "$@"; }
trap 'k delete ns "$NS" --ignore-not-found >/dev/null 2>&1 || true' EXIT
k create namespace "$NS" --dry-run=client -o yaml | k apply -f - >/dev/null
k apply -n "$NS" -f - <<'YAML' >/dev/null
apiVersion: v1
kind: Pod
metadata: {name: guaranteed}
spec:
  nodeSelector: {kubernetes.io/hostname: cka-worker}
  containers:
    - name: c
      image: busybox:1.36.1
      command: ["sleep", "3600"]
      resources: {requests: {cpu: 100m, memory: 128Mi}, limits: {cpu: 100m, memory: 128Mi}}
---
apiVersion: v1
kind: Pod
metadata: {name: burstable}
spec:
  nodeSelector: {kubernetes.io/hostname: cka-worker}
  containers:
    - name: c
      image: busybox:1.36.1
      command: ["sleep", "3600"]
      resources: {requests: {memory: 128Mi}, limits: {memory: 512Mi}}
---
apiVersion: v1
kind: Pod
metadata: {name: besteffort}
spec:
  nodeSelector: {kubernetes.io/hostname: cka-worker}
  containers:
    - name: c
      image: busybox:1.36.1
      command: ["sleep", "3600"]
YAML
k -n "$NS" wait --for=condition=Ready pod --all --timeout=120s >/dev/null
cap_ki="$(k get node cka-worker -o jsonpath='{.status.capacity.memory}')"
[[ "$cap_ki" == *Ki ]] || fail "unexpected capacity format: $cap_ki (expected Ki)"
cap_bytes=$(( ${cap_ki%Ki} * 1024 ))
for p in guaranteed burstable besteffort; do
  real="$(k -n "$NS" exec "$p" -- cat /proc/1/oom_score_adj | tr -d '[:space:]')"
  predicted="$(python3 - "$HERE" "$p" "$cap_bytes" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import who_dies as wd
MI = 1024 ** 2
pods = {"guaranteed": dict(requests={"cpu": 0.1, "memory": 128 * MI}, limits={"cpu": 0.1, "memory": 128 * MI}),
        "burstable": dict(requests={"memory": 128 * MI}, limits={"memory": 512 * MI}),
        "besteffort": dict(requests={}, limits={})}
print(wd.oom_score_adj(dict(name=sys.argv[2], priority=0, **pods[sys.argv[2]]), int(sys.argv[3])))
PY
)"
  echo "$p: real $real, predicted $predicted"
  [[ "$real" == "$predicted" ]] || fail "$p: the kernel says $real but the formula says $predicted: fix who_dies.oom_score_adj"
done
echo "PASS: the oom_score_adj formula matches a real kubelet for all three QoS classes"
