# 03. Broken static pod: kube-scheduler

Lab: kubeadm
Status: not run

## Scenario

In namespace `cka-ts-03` the pod `web` has been `Pending` for minutes with no events at all. Every new pod in the cluster does the same. Fix the cluster so `web` gets scheduled and runs.

```bash
cka/troubleshooting/03-scheduler-static-pod/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-03 describe pod web          # Events: <none>, Node: <none>  -> nothing is scheduling
kubectl -n kube-system get pods                # kube-scheduler-k8s-cp CrashLoopBackOff
kubectl -n kube-system logs kube-scheduler-k8s-cp
#   ... stat /etc/kubernetes/scheduler.config: no such file or directory
labs/kubeadm/ssh.sh k8s-cp -- grep -n kubeconfig /etc/kubernetes/manifests/kube-scheduler.yaml
labs/kubeadm/ssh.sh k8s-cp -- ls /etc/kubernetes/            # real file: scheduler.conf
labs/kubeadm/ssh.sh k8s-cp -- sed -i 's#scheduler.config#scheduler.conf#' /etc/kubernetes/manifests/kube-scheduler.yaml
kubectl -n kube-system get pods -w             # scheduler Running, then web Running
```

If the API server is reachable, `kubectl logs` on the mirror pod is the fastest read. If not, on the node: `crictl ps -a --name kube-scheduler`, then `crictl logs <container-id>`, or read `/var/log/pods/kube-system_kube-scheduler-*/kube-scheduler/0.log`.

## Explanation

Static pods are how kubeadm runs the control plane. The kubelet on `k8s-cp` reads every file in `staticPodPath` (set in `/var/lib/kubelet/config.yaml`, default `/etc/kubernetes/manifests`) and runs those pods directly, without the scheduler or the API server. It then creates a read-only "mirror pod" in the API (name `<pod>-<node>`, here `kube-scheduler-k8s-cp`) so you can see it with kubectl.

| Thing | What it means |
| --- | --- |
| `/etc/kubernetes/manifests/kube-scheduler.yaml` | The source of truth. Edit this file, never the mirror pod. `kubectl edit` or `kubectl delete` on a mirror pod does not change the real pod. |
| `--kubeconfig=/etc/kubernetes/scheduler.conf` | Credentials the scheduler uses to talk to the API server (client cert for `system:kube-scheduler`). Wrong path means it cannot start. |
| `--authentication-kubeconfig`, `--authorization-kubeconfig` | Used to authenticate requests to the scheduler's own HTTPS endpoint (`:10259`). Same file. |
| `--leader-elect=true` | Only one scheduler is active in HA. Lease in `kube-system`. |
| `hostPath` volume `kubeconfig` | Mounts `/etc/kubernetes/scheduler.conf` from the node into the container. A wrong flag path points outside that mount. |
| livenessProbe `https://127.0.0.1:10259/healthz` | How the kubelet decides to restart it. |

Why `Events: <none>` on the pending pod is the key clue: when a pod cannot fit, the scheduler writes a `FailedScheduling` event. No event at all means no scheduler is running. Same logic for controller-manager: if a Deployment has no ReplicaSet, or a ReplicaSet has no pods, look at `kube-controller-manager`.

The kubelet checks the manifest directory about every 20 seconds. After a fix, wait, do not keep editing.

How to check: `kubectl -n kube-system get pod kube-scheduler-k8s-cp` is `1/1 Running`, `kubectl -n cka-ts-03 get pod web -o wide` shows a node.

Exam-speed: always back up a static manifest before you touch it, and keep the backup outside the manifests folder (the kubelet runs every file in there):

```bash
sudo cp /etc/kubernetes/manifests/kube-scheduler.yaml /root/kube-scheduler.yaml.bak
```

## Break it and redo

```bash
cka/troubleshooting/03-scheduler-static-pod/reset.sh
cka/troubleshooting/03-scheduler-static-pod/setup.sh
cka/troubleshooting/03-scheduler-static-pod/verify.sh     # after your fix
```

Variants, each with a backup first:

- Image typo in the manifest (`registry.k8s.io/kube-scheduler:v1.33.99`): `ImagePullBackOff` on the mirror pod.
- Same kubeconfig break on `kube-controller-manager.yaml` (`controller-manager.conf`): pods get scheduled but a new Deployment never creates a ReplicaSet.
- Move the manifest out: `mv /etc/kubernetes/manifests/kube-scheduler.yaml /root/`. The mirror pod disappears entirely.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Static pods are the control plane you do not normally see. On EKS, AWS runs the scheduler and controller-manager for you, so this class of fault is theirs. On a kubeadm or self-managed cluster in a workload account, it is yours.

- The `Events: <none>` reasoning is the same as debugging a stuck account vending request in Control Tower Account Factory: if the Service Catalog provisioned product shows no activity at all, the problem is the orchestrator (the Step Function or pipeline that should pick it up), not the request.
- "Edit the source, not the mirror" is the Terraform drift rule. Changing a mirror pod is like hand-editing an SCP in the console when it is owned by a pipeline: it looks fixed, then the source wins.
- Backup before edit maps to `terraform state pull > backup.tfstate` before a risky state operation.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
