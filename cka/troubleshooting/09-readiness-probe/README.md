# 09 Rollout stuck, pods never Ready

Symptom: `rollout status` hangs. New pods show `0/1 Running`. Old pods keep serving.

Find it:
```bash
kubectl -n s09 get pods                       # new pods 0/1
kubectl -n s09 describe pod <new-pod> | grep -A3 Readiness
kubectl -n s09 describe pod <new-pod> | tail  # Readiness probe failed: connection refused
```
Fix (reference):
```bash
kubectl -n s09 patch deploy web --type=json -p '[{"op":"replace","path":"/spec/template/spec/containers/0/readinessProbe/httpGet/port","value":80}]'
```
Explain: nginx listens on 80. The probe checks 8081, so it always fails. A pod that is not Ready gets no Service traffic, and the rolling update will not remove old pods until new ones are Ready. That is why the app still works while the rollout is stuck. A failing liveness probe would instead restart the container over and over.

Other fix on the exam: `kubectl -n s09 rollout undo deploy/web`.
