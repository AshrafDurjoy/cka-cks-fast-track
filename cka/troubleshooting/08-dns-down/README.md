# 08 Cluster DNS is down

Symptom: pods cannot resolve service names. Apps log "could not resolve host".

Find it:
```bash
kubectl run t --rm -it --image=busybox:1.36 --restart=Never -- nslookup kubernetes.default
kubectl -n kube-system get deploy coredns        # READY 0/0
kubectl -n kube-system get svc kube-dns          # the service exists, nothing behind it
kubectl -n kube-system get endpoints kube-dns    # empty
```
Fix (reference):
```bash
kubectl -n kube-system scale deploy coredns --replicas=2
```
Explain: every pod's `/etc/resolv.conf` points at the `kube-dns` Service IP. CoreDNS pods sit behind that Service. Zero replicas means no endpoints, so every lookup times out. Other exam versions of this fault: a broken Corefile in the `coredns` ConfigMap (check `kubectl -n kube-system logs -l k8s-app=kube-dns`), or a NetworkPolicy blocking port 53.

Real-world tie: same symptom as Route 53 Resolver rules missing in a spoke VPC. The name exists, the path to the resolver does not.
