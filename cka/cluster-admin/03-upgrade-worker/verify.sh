#!/usr/bin/env bash
# PASS when k8s-w1 kubelet runs the upgrade minor and the node is Ready and schedulable. Status: not run.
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

kubelet="$(kc get node k8s-w1 -o jsonpath='{.status.nodeInfo.kubeletVersion}')"
[[ "$kubelet" == "$WANT"* ]] || fail "k8s-w1 kubelet is $kubelet, want $WANT*"
[[ "$(kc get node k8s-w1 -o jsonpath='{.spec.unschedulable}')" != "true" ]] || fail "k8s-w1 is still cordoned"
[[ "$(kc get node k8s-w1 -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}')" == "True" ]] || fail "k8s-w1 is not Ready"
pass "k8s-w1 upgraded to $kubelet and back in service"
