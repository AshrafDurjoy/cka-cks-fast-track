# 01 Image pull failure

Symptom: `kubectl -n s01 get pods` shows ErrImagePull or ImagePullBackOff.

Find it:
```bash
kubectl -n s01 get pods
kubectl -n s01 describe pod -l app=web | tail -20   # Events show the failed pull
```
Fix (reference):
```bash
kubectl -n s01 set image deploy/web nginx=nginx:1.27
```
Explain: the image tag does not exist, so the node cannot pull it. `set image` edits the pod template, which makes the Deployment roll out new pods. `nginx=` is the container name, then the new image. Check: `kubectl -n s01 rollout status deploy/web`.

Real-world tie: same symptom as a wrong ECR tag or a missing pull secret.
