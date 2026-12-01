# 12. etcd space alarm: read it, rank it, recover in order

Lab: kubeadm lab (`labs/kubeadm`) for the functional test. Status: unit and integration tested on fixture output; the cluster scripts are not run. Facts marked "not checked" are from search snippets or memory.

etcd stores everything the API server knows. It limits its database file with `--quota-backend-bytes` (default 2GB, suggested maximum 8GB, from the etcd blog, opened). Past the limit, writes fail with `etcdserver: mvcc: database space exceeded` and the NOSPACE alarm is set. No new pods, no ConfigMap updates, no scaling, until you free space and disarm the alarm (search snippets). The alarm is about etcd's own quota, not host disk.

## Files

| File | What it does |
| --- | --- |
| `etcd_space.py` | Reads `etcdctl endpoint status -w json` (and optionally the text of `etcdctl alarm list`). Shows each member's size, in-use size and what a defrag would reclaim. Gives a state (ok, warning, critical, nospace, corrupt) and prints the recovery steps. It never runs a command. |
| `fake/` | Status JSON for a healthy cluster, a full one, an old etcd version, one with live data near the quota, and two alarm files. |
| `tests/`, `acceptance.md` | The six test levels. |

## Use (not run)

```bash
kubectl -n kube-system exec etcd-<node> -- etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert /etc/kubernetes/pki/etcd/ca.crt --cert /etc/kubernetes/pki/etcd/server.crt --key /etc/kubernetes/pki/etcd/server.key \
  endpoint status -w json > status.json
python3 cka/cluster-admin/12-etcd-nospace/etcd_space.py < status.json
```

## The recovery order, and why

| Step | Why |
| --- | --- |
| compact to the current revision | old revisions are history; compaction marks them free |
| defrag one member at a time, followers first, leader last | defrag gives the freed space back to the file system, and it blocks that member while it runs, so never do all at once |
| check status between members | confirm the member is healthy and smaller before touching the next |
| `alarm disarm` | writes stay refused until the alarm is cleared |
| final `endpoint status` | check every member |

If `dbSizeInUse` is itself near the quota, defrag cannot help. Find what writes so much (large objects, a flood of Events) and fix it, then consider raising the quota.

A CORRUPT alarm is a different problem. The tool gives no compact or defrag step for it: restore from a snapshot.

## Practise it on the kubeadm lab (not scripted, not run)

1. Note the current size with `etcd_space.py`.
2. In `/etc/kubernetes/manifests/etcd.yaml` on the control plane VM, add `--quota-backend-bytes=8388608` (8 MiB) and let the static pod restart. Back up the file first.
3. Create many large ConfigMaps until writes fail with `database space exceeded`, then run the tool on the real output.
4. Follow its steps. Afterwards restore the original manifest.

## Limits

- It treats the quota as 2 GiB unless you pass `--quota-bytes`, and it cannot read the real value from `endpoint status`.
- It prints plain `etcdctl` commands without TLS flags. Add them as in the example above.
- One vendor article (snippet) says to avoid online defrag on etcd v3.5.0 to 3.5.5. The tool notes it when it sees those versions.

## Checked against the installed etcdctl

`tools/tests/test_cli_flags.py` reads the help of etcdctl 3.7.3 on the build machine. It confirms: `compact` is accepted (the help shows the command as `compaction`, so `compact` works as an alias), `defrag` and its `--cluster` flag, `alarm disarm`, `endpoint status` with `--cluster`, and the global flags `--endpoints`, `--cacert`, `--cert`, `--key` and `--write-out`. It does not run etcd, so the JSON fields and the alarm text still come from the etcd blog and from memory. Rerun the test on a newer etcdctl.
