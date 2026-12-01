# 02. Upgrade the control plane with kubeadm

Lab: kubeadm
Status: not run

## Scenario

The kubeadm lab starts one minor behind (`KUBEADM_MINOR` in `labs/versions.env`) so this drill has somewhere to go. Upgrade `k8s-cp` to the newest patch of `KUBEADM_UPGRADE_MINOR`: control plane components and the kubelet, then put the node back in service. The worker comes in scenario 03.

Note: `labs/versions.env` pins the drill to v1.36 then v1.37, matching the exam's v1.37 (verified 2026-12-01). Whether the kind node image and the pkgs.k8s.io repos exist for these minors is not checked; if not, drop both by one.

```bash
cka/cluster-admin/02-upgrade-control-plane/setup.sh
```

## Solution

```bash
labs/kubeadm/ssh.sh k8s-cp -- bash
# 1. point apt at the next minor's repo
sed -i 's#/v1.36/deb/#/v1.37/deb/#' /etc/apt/sources.list.d/kubernetes.list
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.37/deb/Release.key | gpg --dearmor --yes -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
apt-get update && apt-cache madison kubeadm | head -3
# 2. kubeadm first
apt-mark unhold kubeadm && apt-get install -y kubeadm=1.37.x-y.y && apt-mark hold kubeadm
kubeadm upgrade plan
kubeadm upgrade apply v1.37.x
exit
# 3. drain, then kubelet and kubectl
kubectl --context kubeadm-lab drain k8s-cp --ignore-daemonsets --delete-emptydir-data
labs/kubeadm/ssh.sh k8s-cp -- bash
apt-mark unhold kubelet kubectl && apt-get install -y kubelet=1.37.x-y.y kubectl=1.37.x-y.y && apt-mark hold kubelet kubectl
systemctl daemon-reload && systemctl restart kubelet
exit
kubectl --context kubeadm-lab uncordon k8s-cp
kubectl --context kubeadm-lab get nodes          # k8s-cp v1.37.x
```

Replace `x` and `y` with what `apt-cache madison` shows.

## Explanation

| Step | Why | How to check |
| --- | --- | --- |
| One minor at a time | kubeadm only supports upgrading to the next minor (skew policy, not checked for details) | `kubeadm upgrade plan` refuses a jump |
| Per-minor apt repo | pkgs.k8s.io has one repo per minor, so the source line must change | `apt-cache madison kubeadm` lists the new minor |
| `apt-mark hold` | Stops a routine `apt upgrade` from moving Kubernetes by surprise | `apt-mark showhold` |
| `kubeadm upgrade plan` | Shows current and target versions, and certificate renewal | Read it every time |
| `kubeadm upgrade apply vX` | Upgrades static pod manifests for API server, controller manager, scheduler and etcd, and renews certificates | `kubectl -n kube-system get pods -o wide` |
| `drain` before kubelet | Moves workloads off and cordons the node | `get nodes` shows SchedulingDisabled |
| kubelet upgrade and restart | The node version shown by `get nodes` is the kubelet's | `kubectl get nodes` |
| `uncordon` | Lets pods schedule again. Forgetting it is a common exam miss | `spec.unschedulable` empty |

On other control-plane nodes in an HA cluster you run `kubeadm upgrade node`, not `apply`.

## Break it and redo

```bash
CONFIRM_REBUILD=1 cka/cluster-admin/02-upgrade-control-plane/reset.sh   # rebuilds the lab (about 15 minutes)
cka/cluster-admin/02-upgrade-control-plane/setup.sh
cka/cluster-admin/02-upgrade-control-plane/verify.sh   # after your attempt
```

Variant: do it without the solution open, using only `kubeadm upgrade plan` output and the Kubernetes docs page on upgrading kubeadm clusters, which the exam allows.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same shape as a Control Tower or landing-zone version upgrade: read the release notes, upgrade the management plane first, then roll members in waves, with the "drain" being a change freeze and a rollback plan written before you start. On EKS, AWS upgrades the control plane; you still own add-ons and node groups, in that order.

## Sources

- Kubernetes docs pages on kubeadm upgrade, etcd operations, certificates, CSR, Helm and Kustomize (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
