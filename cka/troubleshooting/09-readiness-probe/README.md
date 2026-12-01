# 09. Rollout stuck, new pods never Ready

Lab: kind-cka
Status: not run

## Scenario

In `cka-ts-09`, someone added a readinessProbe to Deployment `web`. `kubectl rollout status` now hangs. New pods show `0/1 Running`, old pods still serve. Make the rollout finish. Keep the probe.

```bash
cka/troubleshooting/09-readiness-probe/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-09 rollout status deploy/web          # Waiting for rollout to finish...
kubectl -n cka-ts-09 get pods                           # new pod 0/1 Running
kubectl -n cka-ts-09 describe pod <new-pod> | tail      # Readiness probe failed: connection refused :8081
kubectl -n cka-ts-09 patch deploy web --type=json \
  -p '[{"op":"replace","path":"/spec/template/spec/containers/0/readinessProbe/httpGet/port","value":80}]'
kubectl -n cka-ts-09 rollout status deploy/web          # successfully rolled out
```

Quick alternative on the exam if the old version was right: `kubectl -n cka-ts-09 rollout undo deploy/web`.

## Explanation

| Field or command | What it does | How to check |
| --- | --- | --- |
| `readinessProbe.httpGet.port` | Port the kubelet calls to decide if the pod may receive traffic. nginx listens on 80, the probe called 8081 | `describe pod` Events |
| `periodSeconds`, `failureThreshold` | How often to probe, and how many failures mark it not ready | `kubectl get pod -o yaml` |
| Rolling update `maxUnavailable` (default 25%) | Old pods are only removed when new ones are Ready. That is why the app keeps working while the rollout is stuck | `kubectl get rs` shows old and new ReplicaSets |
| `rollout status` | Waits for the new ReplicaSet to be fully Ready | Exit code 0 when done |
| `rollout undo` | Goes back to the previous ReplicaSet's pod template | `kubectl rollout history deploy/web` |

Readiness versus liveness: a failing readiness probe removes the pod from Service endpoints. A failing liveness probe restarts the container again and again (CrashLoopBackOff). Wrong port on liveness kills a healthy app.

## Break it and redo

```bash
cka/troubleshooting/09-readiness-probe/reset.sh
cka/troubleshooting/09-readiness-probe/setup.sh
cka/troubleshooting/09-readiness-probe/verify.sh   # after your fix
```

Variant: put the wrong port on a livenessProbe instead and fix it from the restart count and events.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same as an Auto Scaling group instance refresh that stalls because the new instances fail the load balancer health check. Old instances keep serving until new ones pass. A wrong health-check port or path in a launch template update is the classic cause.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
