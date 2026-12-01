# kubeadm lab (Lima, 2 nodes)

Status: not run

Cost: free. Everything runs locally in two Lima VMs on the Mac. No cloud account.

A real kubeadm cluster for the parts of the CKA and CKS that kind cannot fake well: kubelet and systemd, static pod manifests, etcd snapshot and restore, `kubeadm upgrade`, `kubeadm token`, `kubeadm certs`, AppArmor and Falco.

| Item | Value |
| --- | --- |
| VMs | `k8s-cp` (control plane, 2 CPU, 4 GiB), `k8s-w1` (worker, 2 CPU, 3 GiB), 20 GiB disk each |
| OS | Ubuntu 24.04 LTS arm64 (Apple Silicon), Lima `vz` VM type |
| Runtime | containerd from Ubuntu, systemd cgroup driver |
| Kubernetes | kubeadm, kubelet, kubectl from `pkgs.k8s.io` at `KUBEADM_MINOR` in `labs/versions.env` (one minor behind the exam so the upgrade drill has somewhere to go) |
| CNI | Flannel, pinned in `up.sh` (`FLANNEL_VERSION`), pod CIDR `10.244.0.0/16` |
| Network | Lima `user-v2` network, nodes reach each other on `192.168.104.0/24` |
| Host access | API server forwarded to `https://127.0.0.1:6443`, kubeconfig `~/.kube/kubeadm-lab.config`, context `kubeadm-lab` |

Resource needs: about 7 GiB RAM and 4 CPU on top of whatever Colima is using. On a 16 GiB Mac, stop Colima first (`colima stop`). On 32 GiB you can run both.

## Files

| File | What it does |
| --- | --- |
| `k8s-node.yaml` | Lima template for one node. Provisions swap off, kernel modules, sysctls, containerd, kubeadm/kubelet/kubectl, `etcd-client` (for `etcdctl`) and `/etc/crictl.yaml`. |
| `up.sh` | Creates both VMs, runs `kubeadm init` on `k8s-cp`, installs Flannel, joins `k8s-w1`, copies the kubeconfig to the Mac. Idempotent. |
| `down.sh` | Stops and deletes both VMs and removes the kubeconfig. |
| `ssh.sh` | `ssh.sh <node> -- <cmd...>` runs a command as root on a node (`limactl shell <node> sudo ...`). |
| `tests/kubeadm.bats` | Offline tests (files, shellcheck, versions, ssh.sh argument handling) and a live test (`LAB_LIVE=1`) that checks both nodes are Ready. |

## Create

```bash
make kubeadm-up                 # or: labs/kubeadm/up.sh
export KUBECONFIG=~/.kube/kubeadm-lab.config
kubectl --context kubeadm-lab get nodes -o wide
LAB_LIVE=1 bats labs/kubeadm/tests
```

First run downloads the Ubuntu image (about 600 MB) and packages. Expect 10 to 15 minutes. `DRY_RUN=1 labs/kubeadm/up.sh` prints the plan without creating anything.

What `up.sh` does on `k8s-cp`, so you can repeat it by hand:

```bash
echo "KUBELET_EXTRA_ARGS=--node-ip=<cp-ip>" > /etc/default/kubelet
kubeadm init --node-name k8s-cp \
  --kubernetes-version "$(kubeadm version -o short)" \
  --pod-network-cidr 10.244.0.0/16 \
  --apiserver-advertise-address <cp-ip> \
  --apiserver-cert-extra-sans 127.0.0.1,localhost
kubectl apply -f https://github.com/flannel-io/flannel/releases/download/<version>/kube-flannel.yml
kubeadm token create --print-join-command      # run the output on k8s-w1 with --node-name k8s-w1
```

| Flag | Why |
| --- | --- |
| `--node-name` | Lima names the host `lima-k8s-cp`. This keeps the Kubernetes node name equal to the VM name, so scripts use one name. |
| `--kubernetes-version` | Pins the control plane to the installed kubeadm version instead of asking the internet for the latest stable. |
| `--pod-network-cidr` | Gives each node a pod subnet (`node.spec.podCIDR`). Flannel reads it. Must match Flannel's `Network` (10.244.0.0/16 by default). |
| `--apiserver-advertise-address` | The IP the API server announces. Without it kubeadm picks the default-route interface, which is Lima's NAT address and the same on both VMs. |
| `--apiserver-cert-extra-sans` | Adds 127.0.0.1 to the API server cert so the Mac can use the forwarded port without TLS errors. |
| `--node-ip` (kubelet) | Same problem as the advertise address, for the kubelet. |

## Use

```bash
labs/kubeadm/ssh.sh k8s-cp -- bash                         # root shell on the control plane
labs/kubeadm/ssh.sh k8s-w1 -- systemctl status kubelet
labs/kubeadm/ssh.sh k8s-cp -- crictl ps
labs/kubeadm/ssh.sh k8s-cp -- kubectl get pods -A           # root has /root/.kube/config on k8s-cp
```

Scenario scripts that need this lab start with `Lab: kubeadm` in their README and set:

```bash
export KUBE_CONTEXT="${KUBE_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
```

Several scenarios break the cluster on purpose. Every one has a `reset.sh` that restores a backup taken by its `setup.sh`. The upgrade drill (`cka/cluster-admin/04-kubeadm-upgrade`) is one-way: rebuild the lab after it.

## Destroy

```bash
make kubeadm-down               # or: labs/kubeadm/down.sh
labs/kubeadm/down.sh && labs/kubeadm/up.sh      # full rebuild, for example after the upgrade drill
```

## Known risks (not run yet)

- `vz` needs macOS 13 or later. On older macOS set `vmType: qemu` in `k8s-node.yaml`.
- The `ignore` port-forward rule should stop Lima forwarding kubelet and NodePort ports from both VMs. If 6443 is not reachable on the Mac, run `limactl shell k8s-cp ss -ltn` and check Lima's port forward log in `~/.lima/k8s-cp/ha.stderr.log`.
- If the node IPs are not on `192.168.104.0/24`, run `labs/kubeadm/ssh.sh k8s-cp -- ip -4 addr` and set `NODE_NET_PREFIX` before `up.sh`.
