# etcd and the control plane at scale

Status: not run. Interview notes for control-plane roles. Lines marked (checked) come from the etcd monitoring guide opened in sweep cycle 43; the rest are from memory and say so.

## What makes etcd slow

| Cause | Signal | Fix |
| --- | --- | --- |
| Slow disk fsync | `etcd_disk_wal_fsync_duration_seconds` p99 high (rule of thumb under 10 ms, not checked) | Dedicated local SSD or NVMe, no noisy neighbours on the disk |
| Slow backend commit | `etcd_disk_backend_commit_duration_seconds` histogram (checked: exported on `/metrics`) p99 rising | Same disk fix; smaller database |
| Big database | `etcd_mvcc_db_total_size_in_bytes` near the quota (`--quota-backend-bytes`, default about 2 GiB, not checked) | Compaction (the API server compacts on a timer) then `etcdctl defrag` one member at a time |
| Many or large objects | `apiserver_storage_objects` by resource; huge Events, ConfigMaps or CRs | Event TTL, move blobs out of the cluster, fewer CRs per controller |
| Leader churn | `etcd_server_leader_changes_seen_total` rising | Network latency between members, CPU starvation, heartbeat and election timeouts |
| Expensive LISTs | API server latency on LIST, APF rejections (`apiserver_flowcontrol_rejected_requests_total`) | Informers and watches instead of polling; APF to isolate (scenario 09) |

## Health and debugging endpoints (checked)

- `/metrics` on the client port, or on `--listen-metrics-urls`, which also answer `/health`.
- `/livez` and `/readyz` since etcd v3.5.12.
- `/debug/pprof` for Go CPU, heap, mutex and goroutine profiles (`go tool pprof http://localhost:2379/debug/pprof/profile`).

## Clients at scale

- A client that gets **429** should wait for `Retry-After` and back off with jitter, not retry at once (`tools/go/backoff`, tested). client-go does this; scripts and other languages often do not.
- Use **watch** with a resourceVersion and a shared informer cache; one LIST at start, then deltas.
- Paginate big LISTs (`limit` and `continue`).
- API Priority and Fairness protects everyone else while you fix a bad client (`cka/cluster-admin/09-api-priority-fairness`).

## The 5,000-node answer (not checked)

Kubernetes publishes scalability limits (around 5,000 nodes and 150,000 pods per cluster). Past that, teams run many clusters with a fleet layer (MultiKueue, B62) rather than one giant one, and split etcd (events to their own etcd via `--etcd-servers-overrides`).

## Sources

- etcd docs, monitoring guide (etcd.io/docs/v3.5/op-guide/monitoring, opened in sweep cycle 43): metrics endpoint, backend commit histogram, `/health`, `/livez`, `/readyz`, pprof.
- Thresholds, quota default, other metric names, scalability limits and the events override flag: from memory, not checked.
- Kubernetes API Priority and Fairness docs (opened in sweep cycle 42).
