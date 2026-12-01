# 04 Container crashes on start

Symptom: CrashLoopBackOff or RunContainerError.

Find it:
```bash
kubectl -n s04 get pods
kubectl -n s04 describe pod -l app=web | tail -15
kubectl -n s04 logs -l app=web --previous
```
Fix (reference):
```bash
kubectl -n s04 patch deploy web --type=json -p '[{"op":"remove","path":"/spec/template/spec/containers/0/command"}]'
```
Explain: `command` overrides the image's start command. `nginx-wrong` does not exist. Removing the override restores the image default.
