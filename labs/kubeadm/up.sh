#!/usr/bin/env bash
# Creates the 2-node kubeadm lab on Lima: k8s-cp (control plane) and k8s-w1 (worker).
# Status: not run.
# Usage: up.sh              build or resume the lab (idempotent)
#        DRY_RUN=1 up.sh    print the plan, touch nothing (used by tests/kubeadm.bats)
# Result: kubeconfig at ~/.kube/kubeadm-lab.config with context kubeadm-lab.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "$0")" && pwd)"
VERSIONS_FILE="${VERSIONS_FILE:-$LAB_DIR/../versions.env}"
# shellcheck source=../versions.env
source "$VERSIONS_FILE"
: "${KUBEADM_MINOR:?KUBEADM_MINOR missing from $VERSIONS_FILE}"

TEMPLATE="$LAB_DIR/k8s-node.yaml"
SSH="$LAB_DIR/ssh.sh"
CP=k8s-cp
WORKER=k8s-w1
CONTEXT_NAME=kubeadm-lab
KUBECONFIG_OUT="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
# 10.244.0.0/16 is Flannel's default and does not overlap Lima's 192.168.5.0/24 or 192.168.104.0/24.
POD_CIDR="${POD_CIDR:-10.244.0.0/16}"
FLANNEL_VERSION="${FLANNEL_VERSION:-v0.26.7}"
FLANNEL_URL="https://github.com/flannel-io/flannel/releases/download/${FLANNEL_VERSION}/kube-flannel.yml"
# Prefix of the user-v2 network the VMs share.
NODE_NET_PREFIX="${NODE_NET_PREFIX:-192.168.104.}"
CP_MEMORY="${CP_MEMORY:-4}"
WORKER_MEMORY="${WORKER_MEMORY:-3}"

create_args() {
  # $1 node name, $2 memory GiB
  printf '%s\n' create --tty=false --name "$1" --memory "$2" \
    --set ".param.KUBEADM_MINOR=\"$KUBEADM_MINOR\"" "$TEMPLATE"
}

if [[ "${DRY_RUN:-0}" == "1" ]]; then
  echo "KUBEADM_MINOR=$KUBEADM_MINOR"
  echo "POD_CIDR=$POD_CIDR"
  echo "FLANNEL_VERSION=$FLANNEL_VERSION"
  echo "limactl $(create_args "$CP" "$CP_MEMORY" | tr '\n' ' ')"
  echo "limactl $(create_args "$WORKER" "$WORKER_MEMORY" | tr '\n' ' ')"
  echo "kubeadm init on $CP, join $WORKER, CNI flannel $FLANNEL_VERSION"
  echo "kubeconfig=$KUBECONFIG_OUT context=$CONTEXT_NAME"
  exit 0
fi

for tool in limactl kubectl; do
  command -v "$tool" >/dev/null || { echo "$tool not found. Run scripts/bootstrap-mac.sh first." >&2; exit 1; }
done

# shellcheck source=../../lib/resources.sh
source "$LAB_DIR/../../lib/resources.sh"
require_resources 9500 25 "kubeadm lab (2 Lima VMs, 8 GiB)"

on() { "$SSH" "$1" -- bash -s; }

ensure_vm() {
  local name=$1 mem=$2 args=()
  if limactl list -q 2>/dev/null | grep -qx "$name"; then
    echo "VM $name exists"
  else
    mapfile -t args < <(create_args "$name" "$mem")
    limactl "${args[@]}"
  fi
  limactl start "$name"
}

node_ip() {
  "$SSH" "$1" -- ip -4 -o addr show \
    | awk -v p="$NODE_NET_PREFIX" 'index($4, p) == 1 { split($4, a, "/"); print a[1]; exit }'
}

echo "== 1. VMs (Kubernetes $KUBEADM_MINOR)"
ensure_vm "$CP" "$CP_MEMORY"
ensure_vm "$WORKER" "$WORKER_MEMORY"

CP_IP="$(node_ip "$CP")"
W1_IP="$(node_ip "$WORKER")"
[[ -n "$CP_IP" && -n "$W1_IP" ]] || { echo "could not find node IPs on ${NODE_NET_PREFIX}0/24" >&2; exit 1; }
echo "$CP=$CP_IP $WORKER=$W1_IP"

echo "== 2. kubeadm init on $CP"
on "$CP" <<EOF
set -euo pipefail
# Pin the kubelet to the shared network, not Lima's NAT address (same on every VM).
echo "KUBELET_EXTRA_ARGS=--node-ip=$CP_IP" >/etc/default/kubelet
if [ ! -f /etc/kubernetes/admin.conf ]; then
  kubeadm init \
    --node-name $CP \
    --kubernetes-version "\$(kubeadm version -o short)" \
    --pod-network-cidr $POD_CIDR \
    --apiserver-advertise-address $CP_IP \
    --apiserver-cert-extra-sans 127.0.0.1,localhost
fi
mkdir -p /root/.kube
cp /etc/kubernetes/admin.conf /root/.kube/config
EOF

echo "== 3. CNI: flannel $FLANNEL_VERSION"
on "$CP" <<EOF
set -euo pipefail
# --iface-regex makes flannel use the shared network for VXLAN, not the NAT interface.
# Dots are left unescaped on purpose: they match any character, which is fine here.
curl -fsSL "$FLANNEL_URL" \
  | sed 's|- --kube-subnet-mgr|- --kube-subnet-mgr\n        - --iface-regex=^$NODE_NET_PREFIX|' \
  | kubectl apply -f -
EOF

echo "== 4. join $WORKER"
if on "$WORKER" <<<'test -f /etc/kubernetes/kubelet.conf'; then
  echo "$WORKER already joined"
else
  JOIN_CMD="$("$SSH" "$CP" -- kubeadm token create --print-join-command --ttl 30m)"
  on "$WORKER" <<EOF
set -euo pipefail
echo "KUBELET_EXTRA_ARGS=--node-ip=$W1_IP" >/etc/default/kubelet
$JOIN_CMD --node-name $WORKER
EOF
fi

echo "== 5. kubeconfig $KUBECONFIG_OUT (context $CONTEXT_NAME)"
mkdir -p "$(dirname "$KUBECONFIG_OUT")"
"$SSH" "$CP" -- cat /etc/kubernetes/admin.conf >"$KUBECONFIG_OUT"
chmod 600 "$KUBECONFIG_OUT"
# Lima forwards guest port 6443 to 127.0.0.1:6443 on the Mac. The cert has 127.0.0.1 as a SAN.
kubectl --kubeconfig "$KUBECONFIG_OUT" config set-cluster kubernetes --server https://127.0.0.1:6443 >/dev/null
kubectl --kubeconfig "$KUBECONFIG_OUT" config rename-context kubernetes-admin@kubernetes "$CONTEXT_NAME" >/dev/null
kubectl --kubeconfig "$KUBECONFIG_OUT" config use-context "$CONTEXT_NAME" >/dev/null

echo "== 6. wait for nodes Ready"
kubectl --kubeconfig "$KUBECONFIG_OUT" --context "$CONTEXT_NAME" \
  wait --for=condition=Ready node --all --timeout=300s
kubectl --kubeconfig "$KUBECONFIG_OUT" --context "$CONTEXT_NAME" get nodes -o wide

cat <<EOF

kubeadm lab ready.
  export KUBECONFIG=$KUBECONFIG_OUT
  kubectl --context $CONTEXT_NAME get nodes
  $SSH $CP -- bash
EOF
