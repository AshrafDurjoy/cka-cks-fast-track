# 03. Share a volume between containers (emptyDir sidecar)

Lab: kind-cka
Status: not run

## Scenario

Pod `web` in `cka-st-03` runs nginx alone. Rebuild it so nginx writes its logs to a shared `emptyDir` volume named `logs`, and a second container `log-shipper` reads the access log from that volume and prints it. Volume types are in the CKA storage domain (verified 2026-12-01).

```bash
cka/storage/03-emptydir-sidecar/setup.sh
```

## Solution

```bash
kubectl -n cka-st-03 get pod web -o yaml > web-new.yaml   # or start from web.yaml
# add: volumes: [{name: logs, emptyDir: {}}]
# add to app: volumeMounts [{name: logs, mountPath: /var/log/nginx}]
# add container log-shipper: busybox:1.36.1, tail -n+1 -F /var/log/nginx/access.log, same mount, readOnly
kubectl -n cka-st-03 delete pod web
kubectl -n cka-st-03 apply -f web-new.yaml
kubectl -n cka-st-03 exec web -c log-shipper -- wget -qO- http://127.0.0.1 >/dev/null   # containers share the pod network
kubectl -n cka-st-03 logs web -c log-shipper              # GET / lines
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `emptyDir: {}` | Scratch directory created when the pod starts, deleted when the pod is removed. Shared by every container that mounts it | `describe pod` Volumes |
| `emptyDir.medium: Memory` | Backs it with RAM (tmpfs). Counts against memory limits | `kubectl explain pod.spec.volumes.emptyDir` |
| `emptyDir.sizeLimit` | Pod is evicted if it writes more | Events |
| `volumeMounts[].readOnly` | The sidecar cannot change the logs | `touch` fails in log-shipper |
| `-c <container>` | Pick a container for `logs` and `exec` in a multi-container pod | Error without it |
| Native sidecar (`initContainers` with `restartPolicy: Always`) | Newer way to run a sidecar that starts first and stops last (not checked for exam version) | `kubectl explain` |

Volume types to recognise on the exam: `emptyDir` (pod life), `hostPath` (node disk, risky), `configMap` and `secret` (read-only config), `persistentVolumeClaim` (survives the pod), `projected` (several sources in one mount).

Container fields like volumes cannot be added to a running pod. Save the YAML, delete, recreate.

## Break it and redo

```bash
cka/storage/03-emptydir-sidecar/reset.sh
cka/storage/03-emptydir-sidecar/setup.sh
cka/storage/03-emptydir-sidecar/verify.sh   # after your attempt
```

Variant: move the log-shipper into `initContainers` with `restartPolicy: Always` and compare start order in `describe pod`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the CloudWatch agent or Fluent Bit sidecar pattern: the app writes locally, a separate process ships it. In a landing zone the shipper sends to a central log archive account, and the sidecar is where you enforce that every workload logs, without touching app code.

## Sources

- Kubernetes docs pages on StorageClasses, Persistent Volumes, Volumes and StatefulSets (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
