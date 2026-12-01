# 02. Kubelet misconfigured: wrong config path

Lab: kubeadm
Status: not run

## Scenario

After a "small change" to node `k8s-w1`, the node is `NotReady`. The kubelet service keeps restarting. Find the misconfiguration and fix it at the source so the node comes back Ready. Do not reinstall packages.

```bash
cka/troubleshooting/02-kubelet-bad-config/setup.sh
```

## Solution

```bash
kubectl get nodes                                                  # k8s-w1 NotReady
labs/kubeadm/ssh.sh k8s-w1 -- systemctl status kubelet --no-pager  # activating (auto-restart), exit code 1
labs/kubeadm/ssh.sh k8s-w1 -- journalctl -u kubelet --no-pager -n 20
#   ... failed to load kubelet config file, path: /var/lib/kubelet/kubelet-config.yaml ... no such file
labs/kubeadm/ssh.sh k8s-w1 -- systemctl cat kubelet                # shows unit + drop-ins with file paths
labs/kubeadm/ssh.sh k8s-w1 -- ls /var/lib/kubelet/                 # the real file is config.yaml
labs/kubeadm/ssh.sh k8s-w1 -- sed -i 's#kubelet-config.yaml#config.yaml#' \
  /usr/lib/systemd/system/kubelet.service.d/10-kubeadm.conf        # use the path systemctl cat printed
labs/kubeadm/ssh.sh k8s-w1 -- systemctl daemon-reload
labs/kubeadm/ssh.sh k8s-w1 -- systemctl restart kubelet
kubectl get nodes -w
```

## Explanation

How a kubeadm node starts its kubelet. Learn these four files; most kubelet faults live in one of them.

| File | Owner | What is in it |
| --- | --- | --- |
| `/usr/lib/systemd/system/kubelet.service` | kubelet package | `ExecStart=/usr/bin/kubelet` with no flags. |
| `/usr/lib/systemd/system/kubelet.service.d/10-kubeadm.conf` (on some installs `/etc/systemd/system/kubelet.service.d/`) | kubeadm package | Drop-in. Sets `KUBELET_KUBECONFIG_ARGS` (`--bootstrap-kubeconfig`, `--kubeconfig=/etc/kubernetes/kubelet.conf`) and `KUBELET_CONFIG_ARGS=--config=/var/lib/kubelet/config.yaml`, sources the two env files below, and replaces `ExecStart`. |
| `/var/lib/kubelet/config.yaml` | written by `kubeadm init/join` | The KubeletConfiguration: `cgroupDriver: systemd`, `clusterDNS`, `staticPodPath: /etc/kubernetes/manifests`, auth settings. |
| `/var/lib/kubelet/kubeadm-flags.env` | written by kubeadm | `KUBELET_KUBEADM_ARGS`, for example `--container-runtime-endpoint` and `--pod-infra-container-image`. |
| `/etc/default/kubelet` | you | `KUBELET_EXTRA_ARGS`, for local overrides like `--node-ip`. |

| Command | Why |
| --- | --- |
| `systemctl status kubelet` | `activating (auto-restart)` plus `code=exited, status=1/FAILURE` means the binary starts and exits. A config or flag problem, not a stopped service. |
| `journalctl -u kubelet -n 20` | `-n 20` shows the last 20 lines. The first `E` (error) line after `Flag --...` warnings usually names the problem. |
| `systemctl cat kubelet` | Prints the unit and every drop-in, each with its full path. Fastest way to find which file to edit. |
| `systemctl daemon-reload` | systemd caches unit files. Edits to a unit or drop-in do nothing until you reload. Forgetting this is the classic mistake. Edits to `config.yaml` or the env files do not need it, only a restart. |
| `systemctl restart kubelet` | Starts the kubelet with the new arguments. |
| `cat /proc/$(pidof kubelet)/cmdline` | What `verify.sh` uses: the arguments the running process actually got. |

How to check: `systemctl is-active kubelet` is `active` and stays active for 30 seconds, and `kubectl get nodes` shows Ready.

Exam-speed: `ssh` to the node, `sudo -i`, then `journalctl -u kubelet | tail`, `systemctl cat kubelet`, `vim` the file, `systemctl daemon-reload && systemctl restart kubelet`.

## Break it and redo

```bash
cka/troubleshooting/02-kubelet-bad-config/reset.sh
cka/troubleshooting/02-kubelet-bad-config/setup.sh
# stopwatch on, fix it, then:
cka/troubleshooting/02-kubelet-bad-config/verify.sh
```

Bad-flag variant (same symptoms, different file):

```bash
labs/kubeadm/ssh.sh k8s-w1 -- bash -c 'cp /var/lib/kubelet/kubeadm-flags.env /root/flags.bak && sed -i "s/\"$/ --not-a-real-flag=true\"/" /var/lib/kubelet/kubeadm-flags.env && systemctl restart kubelet'
# journal: "unknown flag: --not-a-real-flag". Fix the env file, restart (no daemon-reload needed).
labs/kubeadm/ssh.sh k8s-w1 -- bash -c 'cp /root/flags.bak /var/lib/kubelet/kubeadm-flags.env && systemctl restart kubelet'
```

Wrong cgroup driver variant: set `cgroupDriver: cgroupfs` in `/var/lib/kubelet/config.yaml`. The kubelet starts, then pods fail with a cgroup driver mismatch against containerd.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the "user data or launch template drift" incident. In an EKS or self-managed node group, kubelet arguments come from the launch template user data (`bootstrap.sh --kubelet-extra-args` or nodeadm `NodeConfig`). One bad edit to the shared Terraform module that renders it, and every node launched after the change fails to join while old nodes look fine.

- Treat the kubelet drop-in like an SCP or permission set: one owner, one source of truth in Terraform, versioned, rolled through a sandbox account (for example `acme-sandbox`) before the business landing zone.
- Your "systemctl cat" equivalent in AWS is `aws ec2 describe-launch-template-versions` and diffing the rendered user data between versions.
- Add a canary in the node group rollout: if new nodes do not reach Ready in N minutes, stop the instance refresh. That is the same pattern as a CloudFormation StackSet with a failure tolerance of zero.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
