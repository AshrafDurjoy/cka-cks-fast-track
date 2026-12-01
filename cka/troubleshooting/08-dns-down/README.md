# 08. Cluster DNS is down

Lab: kind-cka
Status: not run

## Scenario

Pods in `cka-ts-08` cannot resolve any Service name. Apps log "could not resolve host". Pod IPs still work. Restore cluster DNS so `kubectl -n cka-ts-08 exec client -- nslookup kubernetes.default` succeeds. This scenario changes `kube-system`, so always run `reset.sh` after.

```bash
cka/troubleshooting/08-dns-down/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-08 exec client -- nslookup kubernetes.default        # times out
kubectl -n cka-ts-08 exec client -- cat /etc/resolv.conf               # nameserver 10.96.0.10
kubectl -n kube-system get svc kube-dns                                # that IP, Service exists
kubectl -n kube-system get endpointslices -l kubernetes.io/service-name=kube-dns   # no endpoints
kubectl -n kube-system get deploy coredns                              # READY 0/0
kubectl -n kube-system scale deploy coredns --replicas=2
kubectl -n kube-system rollout status deploy/coredns
kubectl -n cka-ts-08 exec client -- nslookup kubernetes.default        # answers
```

## Explanation

| Part | What it does | How to check |
| --- | --- | --- |
| `/etc/resolv.conf` in the pod | The kubelet writes it. `nameserver` is the `kube-dns` Service IP, `search` lists `<ns>.svc.cluster.local`, `svc.cluster.local`, `cluster.local`, so short names work | `kubectl exec <pod> -- cat /etc/resolv.conf` |
| `kube-dns` Service | Stable IP in front of the CoreDNS pods. Kept the name `kube-dns` for compatibility | `kubectl -n kube-system get svc kube-dns` |
| CoreDNS Deployment | The DNS server. Zero replicas means no endpoints, so every lookup times out | `kubectl -n kube-system get deploy coredns` |
| `coredns` ConfigMap (`Corefile`) | DNS config. A typo here crashes CoreDNS instead | `kubectl -n kube-system logs -l k8s-app=kube-dns` |

Three common DNS faults, and how they look:
1. CoreDNS has no running pods (this one): lookups time out, Service has no endpoints.
2. Broken Corefile: CoreDNS pods in CrashLoopBackOff, logs show the parse error.
3. NetworkPolicy blocks egress to port 53: only some namespaces fail (see `cka/networking/06-netpol-egress-dns-only`).

## Break it and redo

```bash
cka/troubleshooting/08-dns-down/reset.sh
cka/troubleshooting/08-dns-down/setup.sh
cka/troubleshooting/08-dns-down/verify.sh   # after your fix
```

Variant: instead of scaling to zero, edit the `coredns` ConfigMap and break one brace in the `Corefile`, then delete the CoreDNS pods. Find it from the logs.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the Kubernetes version of a spoke VPC whose DNS queries never reach the Route 53 Resolver inbound endpoint. The name exists, the path to the resolver does not. Debug in the same order: what resolver does the client use, is that resolver up, is the path to it open.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
