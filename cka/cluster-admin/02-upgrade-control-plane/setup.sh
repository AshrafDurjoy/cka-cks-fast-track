#!/usr/bin/env bash
# Checks the lab is on the starting minor and prints the task. Nothing is broken. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
# shellcheck source=../../../labs/versions.env
source "$HERE/../../../labs/versions.env"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"

kc get nodes -o wide
now="$(kc get node k8s-cp -o jsonpath='{.status.nodeInfo.kubeletVersion}')"
[[ "$now" == "v${KUBEADM_MINOR}."* ]] || fail "k8s-cp is at $now, not v${KUBEADM_MINOR}.x. Rebuild the lab (labs/kubeadm/down.sh, up.sh) to repeat this drill."
cat <<EOF
Task: upgrade the control plane node k8s-cp from v${KUBEADM_MINOR} to the latest v${KUBEADM_UPGRADE_MINOR} patch.
Do the worker in scenario 03. Steps on the exam are the same: repo, kubeadm, plan, apply, drain, kubelet and kubectl, restart, uncordon.
EOF
