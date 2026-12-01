# 02. Add readiness and liveness probes

Lab: kind-cka
Status: not run

## Scenario

In `cka-wl-02`, Deployment `api` has no health checks. Add a readiness probe (HTTP GET `/` on 80) and a liveness probe (HTTP GET `/` on 80, `initialDelaySeconds: 10`, `periodSeconds: 15`). Troubleshooting 09 is the broken version of this; here you build it.

```bash
cka/workloads/02-probes/setup.sh
```

## Solution

```bash
kubectl -n cka-wl-02 edit deploy api
```

Under `spec.template.spec.containers[0]` add:

```yaml
readinessProbe:
  httpGet:
    path: /
    port: 80
livenessProbe:
  httpGet:
    path: /
    port: 80
  initialDelaySeconds: 10
  periodSeconds: 15
```

```bash
kubectl -n cka-wl-02 rollout status deploy/api
kubectl -n cka-wl-02 describe pod -l app=api | grep -E "Liveness|Readiness"
```

## Explanation

| Field | What it does | Default (not checked) |
| --- | --- | --- |
| `readinessProbe` | Pod gets Service traffic only while this passes | none |
| `livenessProbe` | Container is restarted when this fails `failureThreshold` times | none |
| `startupProbe` | Holds off liveness until a slow app has started | none |
| `httpGet.path`, `port` | Success is HTTP 200-399 | |
| `tcpSocket`, `exec`, `grpc` | Other probe types: port open, command exit 0, gRPC health | |
| `initialDelaySeconds` | Wait before the first probe | 0 |
| `periodSeconds` | How often | 10 |
| `timeoutSeconds` | How long one probe may take | 1 |
| `failureThreshold` | Failures in a row before acting | 3 |

Rule of thumb: readiness can be strict, liveness should be loose. A liveness probe that checks a database will restart every pod when the database blips.

`kubectl explain pod.spec.containers.livenessProbe` gives every field during the exam.

## Break it and redo

```bash
cka/workloads/02-probes/reset.sh
cka/workloads/02-probes/setup.sh
cka/workloads/02-probes/verify.sh   # after your attempt
```

Variant: replace liveness with a `startupProbe` plus a liveness probe, and explain the difference out loud.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Readiness is a target group health check (in or out of rotation). Liveness is an Auto Scaling group health check that replaces the instance. Mixing them up in either world causes the same outage: healthy capacity removed because of a slow dependency.

## Sources

- Kubernetes docs pages on Deployments, probes, resource management, HPA, ConfigMaps and Secrets, affinity (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
