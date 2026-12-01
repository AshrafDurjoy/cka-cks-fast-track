# 03. kube-bench: kubelet anonymous authentication

Lab: kubeadm
Status: not run

## Scenario

On the kubeadm lab, the kubelet on `k8s-cp` accepts anonymous requests on port 10250 (`setup.sh` turns `authentication.anonymous.enabled` on). Run kube-bench against the node, read the FAIL, fix the kubelet config, and prove an anonymous request now gets 401.

```bash
cks/cluster-setup/03-kube-bench-kubelet/setup.sh
```

## Solution

```bash
labs/kubeadm/ssh.sh k8s-cp -- bash
grep -A3 anonymous /var/lib/kubelet/config.yaml          # enabled: true
# set authentication.anonymous.enabled: false in /var/lib/kubelet/config.yaml
systemctl restart kubelet
curl -sk -o /dev/null -w '%{http_code}\n' https://127.0.0.1:10250/pods   # 401
exit
cks/cluster-setup/03-kube-bench-kubelet/verify.sh            # reruns kube-bench, expects PASS
```

## Explanation

| Item | What it does | How to check |
| --- | --- | --- |
| kubelet API on 10250 | Lists pods, streams logs, runs exec. Open to anonymous users means anyone on the network can do that | `curl -sk https://<node>:10250/pods` |
| `authentication.anonymous.enabled` | Whether requests with no credentials are accepted | `/var/lib/kubelet/config.yaml` |
| `authorization.mode: Webhook` | Kubelet asks the API server whether a caller may do something | same file |
| kube-bench | Runs the CIS Kubernetes Benchmark checks and prints PASS, FAIL, WARN with the fix | `kube-bench-job.yaml` in this folder |
| Restart needed | The kubelet reads its config file at start | `systemctl status kubelet` |

## Break it and redo

```bash
cks/cluster-setup/03-kube-bench-kubelet/reset.sh
cks/cluster-setup/03-kube-bench-kubelet/setup.sh
cks/cluster-setup/03-kube-bench-kubelet/verify.sh
```

Variant: also check `readOnlyPort` (10255) is 0 and that kube-bench agrees.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same as a CIS benchmark run against an AMI or an AWS Config conformance pack: a standard list of controls, an automated scan, a fix, and a re-scan as evidence. On EKS the kubelet settings live in the node group's launch template or bootstrap config.

## Sources

- CIS Kubernetes Benchmark, `aquasecurity/kube-bench` README, Kubernetes docs "Kubelet authentication/authorization": not opened this cycle, not checked.
