# CoreDNS Troubleshooter

Diagnose CoreDNS issues in Kubernetes.

## Key Facts
- Namespace: kube-system
- Service name: kube-dns (NOT coredns!)
- ConfigMap: coredns
- Default IP: 10.96.0.10

## Troubleshooting

```bash
kubectl get pods -n kube-system -l k8s-app=kube-dns
kubectl logs -n kube-system -l k8s-app=kube-dns
kubectl get cm coredns -n kube-system -o yaml
kubectl run test --rm -it --image=busybox -- nslookup kubernetes
```
