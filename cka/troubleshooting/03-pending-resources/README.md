# 03 Pod stuck in Pending

Symptom: new pods stay Pending.

Find it:
```bash
kubectl -n s03 get pods
kubectl -n s03 describe pod -l app=web | grep -A5 Events   # Insufficient cpu
```
Fix (reference):
```bash
kubectl -n s03 set resources deploy/web --requests=cpu=100m
```
Explain: the scheduler places a pod only where the requested CPU fits. `cpu=100` means 100 whole cores. `100m` means 0.1 core. Units are the trap.
