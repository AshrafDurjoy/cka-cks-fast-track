#!/usr/bin/env bash
# PASS when k8s-cp runs the upgrade minor for control plane and kubelet, and is Ready and schedulable. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
# shellcheck source=../../../labs/versions.env
source "$HERE/../../../labs/versions.env"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
WANT="v${KUBEADM_UPGRADE_MINOR}."

kubelet="$(kc get node k8s-cp -o jsonpath='{.status.nodeInfo.kubeletVersion}')"
[[ "$kubelet" == "$WANT"* ]] || fail "k8s-cp kubelet is $kubelet, want $WANT*"
api="$(kc -n kube-system get pod kube-apiserver-k8s-cp -o jsonpath='{.spec.containers[0].image}')"
[[ "$api" == *":${WANT}"* ]] || fail "kube-apiserver image is $api, want tag $WANT*"
[[ "$(kc get node k8s-cp -o jsonpath='{.spec.unschedulable}')" != "true" ]] || fail "k8s-cp is still cordoned (uncordon it)"
[[ "$(kc get node k8s-cp -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}')" == "True" ]] || fail "k8s-cp is not Ready"
pass "control plane and kubelet on k8s-cp at $kubelet"
