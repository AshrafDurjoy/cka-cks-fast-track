#!/usr/bin/env bash
# End to end on kind: install Multus (pinned), make sure the reference CNI plugins exist on the node,
# create the fabric network and two rank pods, run verify.sh, clean up. Needs network on the M1.
# Manifest URL, tag and plugin version not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
MULTUS_VERSION="${MULTUS_VERSION:-v4.1.4}"
CNI_PLUGINS_VERSION="${CNI_PLUGINS_VERSION:-v1.6.1}"
NODE="${NODE:-cka-control-plane}"

kc apply -f "https://raw.githubusercontent.com/k8snetworkplumbingwg/multus-cni/${MULTUS_VERSION}/deployments/multus-daemonset-thick.yml" >/dev/null
wait_for 180 kc -n kube-system rollout status ds/kube-multus-ds --timeout=5s
if ! docker exec "$NODE" test -x /opt/cni/bin/bridge; then
  docker exec "$NODE" sh -c "curl -fsSL https://github.com/containernetworking/plugins/releases/download/${CNI_PLUGINS_VERSION}/cni-plugins-linux-arm64-${CNI_PLUGINS_VERSION}.tgz | tar -xz -C /opt/cni/bin ./bridge ./host-local"
fi
ensure_ns gpu-networking
trap 'kc delete ns gpu-networking --ignore-not-found --wait=false >/dev/null' EXIT
kc apply -f "$HERE/multus/nad.yaml" -f "$HERE/multus/pods.yaml" >/dev/null
kc -n gpu-networking wait --for=condition=Ready pod -l app=ranks --timeout=120s >/dev/null
"$HERE/multus/verify.sh"
