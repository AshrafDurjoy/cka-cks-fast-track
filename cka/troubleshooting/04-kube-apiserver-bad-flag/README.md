# 04. kube-apiserver down: bad flag in the manifest

Lab: kubeadm
Status: not run

## Scenario

Someone "tidied up" the API server configuration on `k8s-cp`. Now every `kubectl` command fails with `connection refused` (or `The connection to the server ... was refused`). Bring the API server back without losing its existing settings.

```bash
cka/troubleshooting/04-kube-apiserver-bad-flag/setup.sh
```

## Solution

kubectl is useless here, so work on the node:

```bash
labs/kubeadm/ssh.sh k8s-cp -- bash          # exam: ssh k8s-cp; sudo -i
crictl ps -a --name kube-apiserver           # Exited, restarting
crictl logs $(crictl ps -a --name kube-apiserver -q | head -1)
#   Error: unknown flag: --authorization-modes
# or, if the container is gone:
tail /var/log/pods/kube-system_kube-apiserver-*/kube-apiserver/*.log
cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.bak
vim /etc/kubernetes/manifests/kube-apiserver.yaml     # --authorization-modes -> --authorization-mode
watch crictl ps --name kube-apiserver                   # Running, then exit the node
kubectl get --raw /readyz                               # ok
```

## Explanation

The API server is a static pod (see scenario 03). When it is down there is no mirror pod to inspect and `kubectl logs` cannot work, so you go one layer lower:

| Tool | What it shows | When to use |
| --- | --- | --- |
| `crictl ps -a --name kube-apiserver` | Containers from containerd, including exited ones (`-a`). `--name` filters by regex. | First look: is it running, exited, or not there at all? |
| `crictl logs <id>` | stdout/stderr of that container, even after it exited. | Flag errors, cert errors, etcd connection errors. |
| `/var/log/pods/<ns>_<pod>_<uid>/<container>/N.log` | The same logs as files, kept by the kubelet. | When the container has been removed or `crictl` is not configured. |
| `journalctl -u kubelet` | The kubelet's view: manifest parse errors (bad YAML never becomes a container). | If `crictl ps -a` shows nothing at all for the API server. |
| `/etc/crictl.yaml` | Tells crictl the containerd socket (`runtime-endpoint: unix:///run/containerd/containerd.sock`). The lab template writes it. | If crictl prints endpoint warnings. |

Flags in this manifest worth knowing by sight:

| Flag | Purpose |
| --- | --- |
| `--advertise-address` | IP other components use to reach this API server. |
| `--authorization-mode=Node,RBAC` | Authorizers in order. `Node` lets kubelets read only what their pods need; `RBAC` for everything else. Removing RBAC or setting `AlwaysAllow` is a CKS finding. |
| `--etcd-servers`, `--etcd-cafile`, `--etcd-certfile`, `--etcd-keyfile` | How it reaches etcd over mTLS. A wrong value gives `connection refused` to 2379 in the log. |
| `--client-ca-file` | CA used to verify client certificates (users, kubelets). |
| `--service-cluster-ip-range` | Range for ClusterIP Services. Must not overlap pod CIDR. |
| `--tls-cert-file`, `--tls-private-key-file` | Serving certificate. |
| `--enable-admission-plugins` | Extra admission plugins (CKS uses this a lot). |

Failure types and how they look:

- Unknown or misspelled flag: container exits within a second, log says `unknown flag`.
- Bad value (wrong path): container exits, log names the file.
- Bad YAML: no container at all, kubelet journal says it could not parse the manifest.
- Wrong etcd endpoint: container runs for a while, readiness fails, log says it cannot reach etcd.

How to check: `kubectl get --raw /readyz` prints `ok`, `kubectl -n kube-system get pod kube-apiserver-k8s-cp` is `1/1 Running`. `verify.sh` also checks anonymous users cannot list pods, so a "fix" that switches to `AlwaysAllow` fails.

## Break it and redo

```bash
cka/troubleshooting/04-kube-apiserver-bad-flag/reset.sh
cka/troubleshooting/04-kube-apiserver-bad-flag/setup.sh
cka/troubleshooting/04-kube-apiserver-bad-flag/verify.sh    # after your fix
```

Variants (back up first, restore with `reset.sh` or your own copy):

- Point `--etcd-servers` at `https://127.0.0.1:2380` (the peer port).
- Break the YAML indentation of one flag. No container appears; only the kubelet journal tells you.
- Point `--client-ca-file` at a missing file.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is a control-plane outage with no API to debug through, the same shape as losing access to the management account because an SCP or permission boundary change locked everyone out. You cannot use the normal tool (console or kubectl), so you need a break-glass path that does not depend on it.

- Kubernetes break-glass is node access plus `crictl` and `/var/log/pods`. AWS break-glass is a root or emergency IAM user in the management account with hardware MFA, documented and tested. Both need a runbook written before the incident.
- The pattern "the logs live somewhere the failed thing does not control" is why CloudTrail goes to a separate log archive account. Same reason the kubelet keeps `/var/log/pods` on disk.
- Flag changes to the API server are config changes to a shared control plane. In a landing zone they go through the same review as an SCP change: pull request, plan, sandbox first.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
