# 05 CreateContainerConfigError

Symptom: pod status CreateContainerConfigError.

Find it:
```bash
kubectl -n s05 get pod app
kubectl -n s05 describe pod app | grep -A3 Events   # couldn't find key mode
kubectl -n s05 get cm app-config -o yaml
```
Fix (reference):
```bash
kubectl -n s05 patch configmap app-config --type merge -p '{"data":{"mode":"prod"}}'
```
Explain: the pod asks for key `mode`. The ConfigMap only has `MODE`. Keys are case sensitive. The kubelet retries, so the pod starts once the key exists. The other fix is to change the pod, but a pod's env cannot be edited in place.
