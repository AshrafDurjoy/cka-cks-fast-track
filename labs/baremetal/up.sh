#!/usr/bin/env bash
# Build a 3-node "bare-metal" Kubernetes cluster on Lima VMs: Ansible node baseline, kubeadm, flannel,
# MetalLB, local-path storage. Writes kubeconfig context "bm". Status: not run.
# Versions are pinned below and not checked; commands from memory of kubeadm 1.36 and Lima 1.x.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
# shellcheck source=../../lib/resources.sh
source "$(cd "$(dirname "$0")/../.." && pwd)/lib/resources.sh"
require_resources 10500 30 "bare-metal lab (3 Lima VMs, 9 GiB)"
NODES=(bm-cp bm-w1 bm-w2)
FLANNEL=v0.26.1
METALLB=v0.14.9
LOCAL_PATH=v0.0.30
WORK="$HERE/.work"
mkdir -p "$WORK"
start=$(date +%s)

for n in "${NODES[@]}"; do
  limactl list -q | grep -qx "$n" || limactl start --name "$n" --tty=false "$HERE/lima-node.yaml"
done

# Ansible over Lima's SSH config.
: > "$WORK/ssh_config"
for n in "${NODES[@]}"; do limactl show-ssh --format=config "$n" >> "$WORK/ssh_config"; done
{
  echo "[k8s]"
  for n in "${NODES[@]}"; do echo "lima-$n"; done
  echo
  echo "[k8s:vars]"
  echo "ansible_ssh_common_args='-F $WORK/ssh_config'"
  echo "ansible_python_interpreter=/usr/bin/python3"
} > "$WORK/inventory.ini"
ansible-playbook -i "$WORK/inventory.ini" "$ROOT/labs/ansible/site.yml"

cp_ip="$(limactl shell bm-cp -- ip -4 -o addr show lima0 | awk '{print $4}' | cut -d/ -f1)"   # interface name not checked
limactl shell bm-cp -- sudo kubeadm init --pod-network-cidr=10.244.0.0/16 \
  --apiserver-advertise-address="$cp_ip" --apiserver-cert-extra-sans=127.0.0.1
join="$(limactl shell bm-cp -- sudo kubeadm token create --print-join-command)"
for n in bm-w1 bm-w2; do
  # shellcheck disable=SC2086  # the join command must split into words
  limactl shell "$n" -- sudo $join
done

limactl shell bm-cp -- sudo cat /etc/kubernetes/admin.conf \
  | sed -e "s#server: https://.*:6443#server: https://127.0.0.1:6443#" > "$WORK/admin.conf"
KUBECONFIG="$WORK/admin.conf" kubectl config rename-context kubernetes-admin@kubernetes bm
KUBECONFIG="$HOME/.kube/config:$WORK/admin.conf" kubectl config view --flatten > "$WORK/merged"
mv "$WORK/merged" "$HOME/.kube/config"

k() { kubectl --context bm "$@"; }
k apply -f "https://github.com/flannel-io/flannel/releases/download/$FLANNEL/kube-flannel.yml"
k apply -f "https://raw.githubusercontent.com/metallb/metallb/$METALLB/config/manifests/metallb-native.yaml"
k apply -f "https://raw.githubusercontent.com/rancher/local-path-provisioner/$LOCAL_PATH/deploy/local-path-storage.yaml"
k wait --for=condition=Ready nodes --all --timeout=600s
k -n metallb-system rollout status deploy/controller --timeout=300s
k apply -f "$HERE/metallb-pool.yaml"
echo "bm cluster up in $(( $(date +%s) - start )) s"
