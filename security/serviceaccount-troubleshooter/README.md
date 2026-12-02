# ServiceAccount Troubleshooter
Token path: /var/run/secrets/kubernetes.io/serviceaccount/token
```bash
kubectl get sa
kubectl auth can-i --list --as=system:serviceaccount:<ns>:<sa>
```
