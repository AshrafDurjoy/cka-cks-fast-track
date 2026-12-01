#!/usr/bin/env bash
# Checks the control plane is already upgraded (scenario 02) and the worker is not. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
# shellcheck source=../../../labs/versions.env
source "$HERE/../../../labs/versions.env"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"

cp_v="$(kc get node k8s-cp -o jsonpath='{.status.nodeInfo.kubeletVersion}')"
w_v="$(kc get node k8s-w1 -o jsonpath='{.status.nodeInfo.kubeletVersion}')"
[[ "$cp_v" == "v${KUBEADM_UPGRADE_MINOR}."* ]] || fail "do scenario 02 first: k8s-cp is $cp_v"
[[ "$w_v" == "v${KUBEADM_MINOR}."* ]] || fail "k8s-w1 is $w_v, not v${KUBEADM_MINOR}.x; rebuild the lab to repeat"
kc create deploy cka-ca-03-web --image=nginx:1.27.3 --replicas=2 -n default --dry-run=client -o yaml | kc apply -f -
echo "Task: upgrade worker k8s-w1 to v${KUBEADM_UPGRADE_MINOR} without losing the default/cka-ca-03-web pods for long."
