# 03. Upgrade a worker node

Lab: kubeadm (after scenario 02)
Status: not run

## Scenario

The control plane is on the new minor. Upgrade worker `k8s-w1` to match, and keep the `default/cka-ca-03-web` Deployment running (it moves to the control plane only if the control plane has no taint; on kubeadm it does, so expect a short outage on a 2-node lab and say so).

```bash
cka/cluster-admin/03-upgrade-worker/setup.sh
```

## Solution

```bash
kubectl --context kubeadm-lab drain k8s-w1 --ignore-daemonsets --delete-emptydir-data
labs/kubeadm/ssh.sh k8s-w1 -- bash
sed -i 's#/v1.33/deb/#/v1.34/deb/#' /etc/apt/sources.list.d/kubernetes.list
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.34/deb/Release.key | gpg --dearmor --yes -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
apt-get update
apt-mark unhold kubeadm kubelet kubectl
apt-get install -y kubeadm=1.34.x-y.y
kubeadm upgrade node
apt-get install -y kubelet=1.34.x-y.y kubectl=1.34.x-y.y
apt-mark hold kubeadm kubelet kubectl
systemctl daemon-reload && systemctl restart kubelet
exit
kubectl --context kubeadm-lab uncordon k8s-w1
kubectl --context kubeadm-lab get nodes
```

## Explanation

| Step | Why | How to check |
| --- | --- | --- |
| `drain` | Evicts pods respecting PodDisruptionBudgets, then cordons | Pods Pending or moved |
| `--ignore-daemonsets` | DaemonSet pods (kube-proxy, flannel) cannot move; skip them | drain refuses without it |
| `--delete-emptydir-data` | Pods with emptyDir lose that data; you accept it explicitly | drain refuses without it |
| `kubeadm upgrade node` | On a worker, updates the local kubelet configuration. On extra control-plane nodes, also the static pods | Output lists what changed |
| kubelet upgrade | This is what changes the version in `get nodes` | `get nodes` |
| `uncordon` | Back in service | `SchedulingDisabled` gone |

The exam usually asks for one node, and usually tells you to ssh to it. Read whether the version wanted is a specific patch.

## Break it and redo

```bash
CONFIRM_REBUILD=1 cka/cluster-admin/03-upgrade-worker/reset.sh   # rebuilds the lab
cka/cluster-admin/02-upgrade-control-plane/solution.sh             # get the control plane ahead again
cka/cluster-admin/03-upgrade-worker/setup.sh
cka/cluster-admin/03-upgrade-worker/verify.sh   # after your attempt
```

Variant: add a PodDisruptionBudget with `minAvailable: 2` for the web Deployment and read what `drain` does now.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is a rolling node-group upgrade: drain respecting disruption budgets, replace or upgrade, return to service, one batch at a time. A PodDisruptionBudget is the workload owner's statement of how much disruption the platform may cause, much like a maintenance window agreed per account.

## Sources

- Kubernetes docs pages on kubeadm upgrade, etcd operations, certificates, CSR, Helm and Kustomize (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
