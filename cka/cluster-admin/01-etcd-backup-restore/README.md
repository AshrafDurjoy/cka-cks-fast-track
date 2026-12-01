# 01. etcd snapshot, loss, restore

Lab: kubeadm
Status: not run

## Scenario

On the kubeadm lab, ConfigMap `cka-ca-01/keep` holds data you must not lose. Take an etcd snapshot to `/opt/backup/etcd.db` on `k8s-cp`, delete the namespace to simulate loss, restore the snapshot into `/var/lib/etcd-restore`, point etcd at it, and show the ConfigMap is back. Cluster lifecycle and HA control plane are in the CKA curriculum (verified 2026-12-01). The older notes in `../etcd-backup-restore.md` cover the same commands.

```bash
make kubeadm-up
cka/cluster-admin/01-etcd-backup-restore/setup.sh
```

## Solution

```bash
labs/kubeadm/ssh.sh k8s-cp -- bash
grep -E "listen-client-urls|cert-file|key-file|trusted-ca-file|data-dir" /etc/kubernetes/manifests/etcd.yaml
export ETCDCTL_API=3
etcdctl snapshot save /opt/backup/etcd.db --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
etcdctl snapshot status /opt/backup/etcd.db -w table
exit
kubectl --context kubeadm-lab delete ns cka-ca-01                       # the "accident"
labs/kubeadm/ssh.sh k8s-cp -- bash
etcdctl snapshot restore /opt/backup/etcd.db --data-dir /var/lib/etcd-restore
vi /etc/kubernetes/manifests/etcd.yaml      # volumes: etcd-data hostPath path -> /var/lib/etcd-restore
exit
kubectl --context kubeadm-lab -n cka-ca-01 get configmap keep          # back, after a minute
```

## Explanation

| Part | What it does | How to check |
| --- | --- | --- |
| etcd | Stores every Kubernetes object. Lose it and the cluster forgets everything | `kubectl -n kube-system get pod etcd-k8s-cp` |
| `ETCDCTL_API=3` | Selects the v3 API. Newer etcdctl uses v3 by default (not checked) | `etcdctl version` |
| `--endpoints`, `--cacert`, `--cert`, `--key` | etcd only talks mTLS. Paths come from the etcd manifest flags | `grep` the manifest |
| `snapshot save` | Point-in-time copy of the keyspace, from a live member | `snapshot status` shows hash, revision, keys |
| `snapshot restore --data-dir` | Builds a new data directory from the snapshot. Never restore over the live directory. Newer etcd moves restore to `etcdutl` (not checked) | `ls /var/lib/etcd-restore/member` |
| Static pod manifest | The kubelet watches `/etc/kubernetes/manifests` and restarts etcd when the file changes. Change only the `hostPath` of the `etcd-data` volume; the path inside the container stays `/var/lib/etcd` | `crictl ps | grep etcd` |

The restore is a time machine for the whole cluster: everything created after the snapshot is gone. On the exam, read whether the task wants the snapshot on the node or on the host, and use the exact path given.

## Break it and redo

```bash
cka/cluster-admin/01-etcd-backup-restore/reset.sh
cka/cluster-admin/01-etcd-backup-restore/setup.sh
cka/cluster-admin/01-etcd-backup-restore/verify.sh   # after your attempt
```

Variant: restore into `/var/lib/etcd-restore-2` the second time, and get the cert paths from `kubectl -n kube-system describe pod etcd-k8s-cp` instead of the file.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the disaster-recovery runbook you would write for any state store: scheduled snapshots, stored off the host (on EKS AWS runs etcd for you, so the equivalent is Velero backups to S3 in a backup account with object lock), and a restore that is practised, timed and written down. An untested backup is a hope, not a control.

## Sources

- Kubernetes docs pages on kubeadm upgrade, etcd operations, certificates, CSR, Helm and Kustomize (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
- etcd docs (etcd.io) "Disaster recovery" and "Hardware recommendations", listed in `docs/enterprise-patterns.md`: not opened this cycle, not checked.
