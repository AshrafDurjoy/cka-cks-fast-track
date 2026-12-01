# Progress tracker

Scenario loop: fix seen, explained, redone timed. Write real stopwatch times only.

## CKA troubleshooting (runnable with `scripts/scenario.sh`)

| # | Scenario | Selftest OK | Fix seen | Explained | Timed 1 | Timed 2 |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | Image pull failure | | | | | |
| 02 | Service has no endpoints | | | | | |
| 03 | Pending, CPU units | | | | | |
| 04 | Bad container command | | | | | |
| 05 | ConfigMap key missing | | | | | |
| 06 | NetworkPolicy deny | | | | | |
| 07 | Node NotReady (kubelet) | | | | | |
| 08 | Cluster DNS down | | | | | |
| 09 | Readiness probe, stuck rollout | | | | | |
| 10 | RBAC forbidden | | | | | |
| 11 | Service targetPort wrong | | | | | |
| 12 | Expose on NodePort 30080 | | | | | |
| 13 | Default-deny egress breaks DNS | | | | | |
| 14 | PVC Pending, missing StorageClass | | | | | |
| 15 | Pin model to GPU node (label, taint) | | | | | |

## Cluster admin (needs a kubeadm VM lab)

| Task | Done | Time |
| --- | --- | --- |
| etcd backup and restore | | |
| kubeadm upgrade control plane and worker | | |

## AI infra

| Stage | Ran | Notes |
| --- | --- | --- |
| 1 Ollama on kind | | |
