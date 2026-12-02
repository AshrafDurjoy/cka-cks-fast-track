# Acceptance Criteria: ResourceQuota and LimitRange Compliance Checker (B100)

**Status: not run** (requires cluster with resources deployed)

## Unit Tests (21 tests)
- [x] parse_resource_value handles integer CPU
- [x] parse_resource_value handles millicpu
- [x] parse_resource_value handles Gi memory
- [x] parse_resource_value handles Mi memory
- [x] parse_resource_value handles Ki memory
- [x] parse_resource_value handles plain bytes
- [x] check_limitrange validates valid LimitRange
- [x] check_limitrange flags missing defaults
- [x] check_limitrange flags min exceeding default
- [x] check_resourcequota validates valid quota
- [x] check_resourcequota flags high usage (>80%)
- [x] check_resourcequota flags exceeded quota
- [x] check_quota_limitrange_alignment validates aligned config
- [x] check_quota_limitrange_alignment flags quota without LimitRange
- [x] check_pod_compliance validates compliant pod
- [x] check_pod_compliance flags pod exceeding max
- [x] check_pod_compliance flags pod without resources
- [x] check_namespace_compliance validates compliant namespace
- [x] check_namespace_compliance flags namespace without quota
- [x] limit-to-request ratio within limit passes
- [x] limit-to-request ratio exceeding limit is flagged

## Shell Tests (3 tests)
- [x] integration.sh: quota_compliance.py runs correctly
- [x] functional.sh: resource parsing and checks work
- [x] e2e.sh: JSON output and multiple fixtures work

## Portable Run
```bash
# From repo root
python3 cka/cluster-admin/16-quota-compliance/tests/test_quota_compliance.py -v
bash cka/cluster-admin/16-quota-compliance/tests/integration.sh
bash cka/cluster-admin/16-quota-compliance/tests/functional.sh
bash cka/cluster-admin/16-quota-compliance/tests/e2e.sh

# Or via make
make offline
```

## References
- ResourceQuota: https://kubernetes.io/docs/concepts/policy/resource-quotas/
- LimitRange: https://kubernetes.io/docs/concepts/policy/limit-range/
