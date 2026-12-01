# 12 Expose a Deployment on a NodePort

Task (exam style): make `web` in `s12` reachable on every node at port 30080.

Fix (reference):
```bash
kubectl -n s12 patch svc web -p '{"spec":{"type":"NodePort","ports":[{"port":80,"targetPort":80,"nodePort":30080}]}}'
```
Faster on the exam, when allowed to recreate:
```bash
kubectl -n s12 delete svc web
kubectl -n s12 expose deploy web --type=NodePort --port=80 --dry-run=client -o yaml > svc.yaml
# add nodePort: 30080 under ports, then
kubectl apply -f svc.yaml
```
Check: `kubectl -n s12 get svc web` shows `80:30080/TCP`.

Explain: three service types build on each other. ClusterIP is inside the cluster only. NodePort adds a port (30000-32767 by default) on every node. LoadBalancer adds a cloud load balancer on top of the NodePort. `kubectl expose` cannot set a fixed nodePort, so you edit YAML.

Real-world tie: on EKS a LoadBalancer Service creates an NLB. In a landing zone that is a public entry point a guardrail may need to block.
