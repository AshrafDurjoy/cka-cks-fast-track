# 14 PVC stuck in Pending

Symptom: pod Pending, PVC Pending.

Find it:
```bash
kubectl -n s14 get pvc,pod
kubectl -n s14 describe pvc data | tail      # storageclass "fast-ssd" not found
kubectl get storageclass                     # kind ships "standard"
```
Fix (reference): recreate the PVC with a class that exists, then recreate the pod. See `fix.sh`.

Explain:
- A PVC asks for storage. A StorageClass says how to make it (the provisioner). No class, no volume.
- `storageClassName` cannot be edited on a PVC after it is created, so you delete and recreate.
- A pod's volumes cannot be edited either. Save it with `kubectl get pod app -o yaml > app.yaml`, then delete and reapply.
- kind's `standard` class uses `WaitForFirstConsumer`: the PVC stays Pending until a pod uses it. That Pending is normal. Read the events to tell the two apart.

Real-world tie: on EKS the class maps to EBS via the CSI driver. A missing driver or IAM role gives the same Pending.
