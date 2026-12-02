#!/usr/bin/env bash
# End to end on the M1: create the tas kind cluster (4 labelled workers), install Kueue, apply TAS
# objects and Jobs, run verify.sh. With MULTIKUEUE=1, also create a worker kind cluster, register it
# from the manager with a kubeconfig Secret, and check a Job runs there. Needs about 8 GB for both
# clusters. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/resources.sh
source "$(cd "$(dirname "$0")/../../.." && pwd)/lib/resources.sh"
if [[ "${MULTIKUEUE:-0}" == 1 ]]; then
  require_resources 8000 15 "Kueue topology lab with MultiKueue (two clusters)" 9216
else
  require_resources 5000 12 "Kueue topology lab" 6144
fi
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
export KUBE_CONTEXT=kind-tas
kind get clusters | grep -qx tas || kind create cluster --name tas --config "$HERE/kind-config.yaml"
"$HERE/install.sh" kind-tas
kc apply --server-side -f "$HERE/topology.yaml" >/dev/null
kc apply -f "$HERE/jobs.yaml" >/dev/null
"$HERE/verify.sh"

if [[ "${MULTIKUEUE:-0}" == 1 ]]; then
  kind get clusters | grep -qx tas-worker || kind create cluster --name tas-worker
  "$HERE/install.sh" kind-tas-worker
  kubectl --context kind-tas-worker apply --server-side -f "$HERE/multikueue/worker.yaml" >/dev/null
  # kind's internal kubeconfig points at the worker's control-plane container on the kind network.
  kind get kubeconfig --name tas-worker --internal > "${TMPDIR:-/tmp}/tas-worker.kubeconfig"
  kc -n kueue-system create secret generic worker-1-kubeconfig \
    --from-file=kubeconfig="${TMPDIR:-/tmp}/tas-worker.kubeconfig" --dry-run=client -o yaml | kc apply -f - >/dev/null
  rm -f "${TMPDIR:-/tmp}/tas-worker.kubeconfig"
  kc apply --server-side -f "$HERE/multikueue/manager.yaml" >/dev/null
  kc -n kueue-tas create job remote-1 --image=busybox:1.36.1 --dry-run=client -o yaml -- sleep 30 \
    | python3 -c 'import sys,yaml; d=yaml.safe_load(sys.stdin); d["metadata"].setdefault("labels",{})["kueue.x-k8s.io/queue-name"]="dispatch"; print(yaml.safe_dump(d))' \
    | kc apply -f - >/dev/null
  wait_for 180 kubectl --context kind-tas-worker -n kueue-tas get job remote-1 || fail "remote-1 was not dispatched to the worker"
  echo "PASS: MultiKueue dispatched remote-1 to tas-worker"
fi
