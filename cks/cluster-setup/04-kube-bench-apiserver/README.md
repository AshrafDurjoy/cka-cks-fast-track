# 04. kube-bench: API server profiling

Lab: kubeadm
Status: not run

## Scenario

The API server on `k8s-cp` runs with profiling on (the upstream default), so `/debug/pprof/` answers. kube-bench flags it. Set `--profiling=false` in the static pod manifest, wait for the API server to come back, and prove the endpoint is gone.

```bash
cks/cluster-setup/04-kube-bench-apiserver/setup.sh
```

## Solution

```bash
labs/kubeadm/ssh.sh k8s-cp -- bash
cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.bak   # back up outside the manifests dir
vi /etc/kubernetes/manifests/kube-apiserver.yaml     # add: - --profiling=false
exit
kubectl --context kubeadm-lab get --raw /readyz                 # wait until ok
kubectl --context kubeadm-lab get --raw /debug/pprof/            # now fails
cks/cluster-setup/04-kube-bench-apiserver/verify.sh
```

## Explanation

| Item | What it does | How to check |
| --- | --- | --- |
| `--profiling` | Exposes Go profiling endpoints with internal detail about the API server | `get --raw /debug/pprof/` |
| Static pod manifest | The kubelet restarts the API server whenever the file changes | `crictl ps --name kube-apiserver` |
| Backup outside `/etc/kubernetes/manifests` | Any YAML in that folder is started as a static pod, including your backup | `ls /etc/kubernetes/manifests` |
| kube-bench `master` target | Runs the control-plane section (1.2.x checks) | `kube-bench-job.yaml` |

If the API server does not come back, read `crictl logs` for the kube-apiserver container: a typo in a flag stops it starting.

## Break it and redo

```bash
cks/cluster-setup/04-kube-bench-apiserver/reset.sh
cks/cluster-setup/04-kube-bench-apiserver/setup.sh
cks/cluster-setup/04-kube-bench-apiserver/verify.sh
```

Variant: find one more FAIL in the kube-bench output (for example audit logging flags) and fix it the same way.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Like removing debug endpoints and default-on diagnostics from a managed service before go-live, and proving it with a scan. On EKS the control plane flags belong to AWS, so the equivalent evidence is the EKS configuration and a CIS EKS benchmark run.

## Sources

- CIS Kubernetes Benchmark, `aquasecurity/kube-bench` README, kube-apiserver flag reference: not opened this cycle, not checked.
