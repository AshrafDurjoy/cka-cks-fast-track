# ETCD Health Checker (B107)

Diagnoses etcd cluster health and provides backup/restore guidance.

## Why etcd Matters

etcd stores ALL Kubernetes cluster state:
- Every Pod, Deployment, Service definition
- All ConfigMaps and Secrets
- RBAC policies and CRDs
- If etcd is gone, your cluster is gone

## Usage

```bash
# Check health (demo mode)
python3 etcd_health.py

# JSON output
python3 etcd_health.py --json

# Generate backup command
python3 etcd_health.py --backup-cmd /backup/etcd-$(date +%Y%m%d).db

# Generate restore command
python3 etcd_health.py --restore-cmd /backup/etcd-20261202.db
```

## Quorum Rules

| Members | Quorum Needed | Fault Tolerance |
|---------|---------------|-----------------|
| 1 | 1 | 0 |
| 3 | 2 | 1 |
| 5 | 3 | 2 |
| 7 | 4 | 3 |

**Rule: (n/2) + 1 members needed for quorum**

## Common Issues

### No Leader
```
Symptoms: API server slow/unresponsive
Cause: Network partition or member crash
Fix: Check connectivity, restart unhealthy member
```

### Lost Quorum
```
Symptoms: Cluster read-only or down
Cause: Majority of members offline
Fix: Restore from backup to single node
```

### NOSPACE Alarm
```
Symptoms: Writes blocked, API server 503
Cause: etcd database exceeded quota
Fix:
1. etcdctl compact <revision>
2. etcdctl defrag
3. etcdctl alarm disarm
```

### CORRUPT Alarm
```
Symptoms: Data inconsistency
Cause: Disk corruption, unclean shutdown
Fix: Restore from backup immediately
```

## Backup Command

```bash
ETCDCTL_API=3 etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /backup/etcd-$(date +%Y%m%d).db
```

## Restore Command

```bash
# 1. Stop kubelet
systemctl stop kubelet

# 2. Restore snapshot
ETCDCTL_API=3 etcdctl snapshot restore /backup/etcd.db \
  --data-dir=/var/lib/etcd-restore

# 3. Update etcd manifest
sed -i 's|/var/lib/etcd|/var/lib/etcd-restore|g' \
  /etc/kubernetes/manifests/etcd.yaml

# 4. Start kubelet
systemctl start kubelet
```

## Health Check Commands

```bash
# Endpoint health
etcdctl endpoint health --cluster

# Member list
etcdctl member list

# Check alarms
etcdctl alarm list

# Cluster status
etcdctl endpoint status --cluster -w table
```

## CKA Exam Relevance

etcd backup/restore is a CKA exam topic:
- Backup before upgrades
- Restore after disaster
- Understanding quorum
- Using etcdctl with TLS

## Tests

```bash
# Unit tests (21)
python3 tests/test_etcd_health.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline helper.** Generates commands and diagnoses parsed output.
Does not connect to live etcd.
