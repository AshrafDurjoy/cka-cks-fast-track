# Acceptance Criteria: ETCD Health Checker (B107)

**Status: not run** (requires cluster with etcd)

## Unit Tests (21 tests)
- [x] parse_health_output healthy
- [x] parse_health_output unhealthy
- [x] parse_health_output invalid
- [x] parse_member_list
- [x] parse_member_list empty
- [x] quorum_needed 3 members
- [x] quorum_needed 5 members
- [x] quorum_needed 1 member
- [x] has_quorum true
- [x] has_quorum false
- [x] parse_alarms none
- [x] parse_alarms NOSPACE
- [x] parse_alarms CORRUPT
- [x] diagnose_cluster healthy
- [x] diagnose_cluster no leader
- [x] diagnose_cluster lost quorum
- [x] diagnose_cluster alarm
- [x] get_recommendations no leader
- [x] get_recommendations lost quorum
- [x] get_recommendations NOSPACE
- [x] get_backup_command

## Shell Tests (3 tests)
- [x] integration.sh: backup/restore commands
- [x] functional.sh: quorum and alarm logic
- [x] e2e.sh: JSON output

## Portable Run
```bash
# From repo root
python3 cka/cluster-admin/17-etcd-health/tests/test_etcd_health.py -v
bash cka/cluster-admin/17-etcd-health/tests/integration.sh
bash cka/cluster-admin/17-etcd-health/tests/functional.sh
bash cka/cluster-admin/17-etcd-health/tests/e2e.sh

# Or via make
make offline
```

## References
- Operating etcd: https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/
