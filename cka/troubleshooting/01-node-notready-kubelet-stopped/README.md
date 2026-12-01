# 01. Node NotReady: kubelet stopped

Lab: kubeadm
Status: not run

## Scenario

Worker node `k8s-w1` shows `NotReady`. New pods are not landing on it and pods already there are marked for eviction after a few minutes. Find out why and bring the node back so it stays healthy after a reboot.

```bash
cka/troubleshooting/01-node-notready-kubelet-stopped/setup.sh
```

## Solution

```bash
kubectl get nodes                                   # k8s-w1 NotReady
kubectl describe node k8s-w1 | grep -A8 Conditions  # "Kubelet stopped posting node status"
labs/kubeadm/ssh.sh k8s-w1 -- systemctl status kubelet --no-pager   # inactive (dead), disabled
labs/kubeadm/ssh.sh k8s-w1 -- systemctl enable --now kubelet
kubectl get nodes -w                                # Ready within about 30 seconds
```

On the exam you `ssh` to the node and run the same thing with `sudo`:

```bash
ssh k8s-w1
sudo systemctl status kubelet
sudo journalctl -u kubelet --no-pager | tail -20
sudo systemctl enable --now kubelet
exit
```

## Explanation

The kubelet is the agent on every node. It registers the node, runs the pods assigned to it, and every few seconds renews a Lease in `kube-node-lease` and updates `node.status`. The node controller in kube-controller-manager watches those heartbeats. If none arrive for the grace period (about 40 to 50 seconds depending on version), it sets the `Ready` condition to `Unknown` and taints the node with `node.kubernetes.io/unreachable`. After about 5 minutes pods without a matching toleration are evicted.

| Command | What it does | How to check |
| --- | --- | --- |
| `kubectl get nodes` | Lists nodes and their Ready status. | `STATUS` column. |
| `kubectl describe node k8s-w1` | Shows Conditions, Taints, capacity, recent events. | `Ready  Unknown  NodeStatusUnknown  Kubelet stopped posting node status` means the kubelet is gone, not the container runtime or CNI. |
| `systemctl status kubelet` | systemd state of the unit: `Loaded` line shows enabled/disabled, `Active` line shows running/dead/activating. | `inactive (dead)` with no error means someone stopped it. `activating (auto-restart)` means it is crashing; read the journal. |
| `journalctl -u kubelet` | Kubelet logs. `-u` filters to one unit, `--no-pager` prints instead of opening less, `-f` follows. | Last lines show why it stopped or failed. |
| `systemctl enable --now kubelet` | `enable` creates the boot symlink, `--now` also starts it. One command fixes both halves. | `systemctl is-active kubelet` prints `active`, `systemctl is-enabled kubelet` prints `enabled`. |

Status reading for node problems, in order:

1. `Ready=Unknown`: the kubelet is not reporting. Check the kubelet service.
2. `Ready=False` with a message about the runtime: containerd is down. `systemctl status containerd`.
3. `Ready=False` with `NetworkPluginNotReady` or `cni plugin not initialized`: CNI pods or `/etc/cni/net.d` problem.
4. `MemoryPressure`, `DiskPressure`, `PIDPressure` = True: resources on the node, not the kubelet.

Why `enable` matters: `systemctl start` alone fixes it until the next reboot. The exam checks the node state at the end, and a grader may reboot. Always `enable --now`.

`verify.sh` checks three things: kubelet active, kubelet enabled, node Ready.

## Break it and redo

```bash
cka/troubleshooting/01-node-notready-kubelet-stopped/reset.sh
cka/troubleshooting/01-node-notready-kubelet-stopped/setup.sh
# start the stopwatch, fix it from kubectl get nodes only, no notes
cka/troubleshooting/01-node-notready-kubelet-stopped/verify.sh
```

Variants to try once the basic one is under 2 minutes:

- Stop containerd instead: `labs/kubeadm/ssh.sh k8s-w1 -- systemctl stop containerd`. Note how the Ready message differs.
- Mask the kubelet: `labs/kubeadm/ssh.sh k8s-w1 -- systemctl mask kubelet`. `enable --now` now fails; you need `systemctl unmask kubelet` first.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

A NotReady node is the Kubernetes version of an EC2 instance failing its instance status check in a vended workload account. The AWS control plane is fine, the agent on the box is not. The same split applies to ownership: the platform team (you, as Cloud Foundation) owns the control plane and the node image, the workload team owns what runs on it.

Where it shows up in landing zone work:

- Golden AMI or node image pipelines: a hardening step that disables or masks a unit (CIS benchmarks touch systemd units) can ship nodes that join and then go NotReady after the first reboot. Add a post-bake check that `kubelet` is enabled, the same way you would check the SSM agent is enabled in an AMI.
- Guardrails and observability: an EventBridge rule on EC2 status check failures maps to an alert on `kube_node_status_condition{condition="Ready",status!="true"}`. Put both in the account baseline, not in each team's stack.
- Patching: SSM Patch Manager or unattended-upgrades restarting services is the usual cause of "nobody touched it but it stopped". Hold kubelet packages (`apt-mark hold`) as the kubeadm lab does.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
