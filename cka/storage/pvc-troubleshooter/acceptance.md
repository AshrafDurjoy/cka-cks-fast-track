# Acceptance Criteria: PVC Troubleshooter (B109)

**Status: not run** (requires cluster with storage)

## Unit Tests (19 tests)
- [x] get_pvc_status Pending
- [x] get_pvc_status Bound
- [x] capacity_matches true
- [x] capacity_matches false (too small)
- [x] access_modes_match true
- [x] access_modes_match false
- [x] storage_class_matches true
- [x] storage_class_matches false
- [x] pv_is_available true
- [x] pv_is_available Bound
- [x] pv_is_available Released
- [x] diagnose_pvc no matching PV
- [x] diagnose_pvc storage class not found
- [x] diagnose_pvc Bound
- [x] get_recommendations no matching PV
- [x] get_recommendations storage class
- [x] parse_storage_size Gi
- [x] parse_storage_size Mi
- [x] parse_storage_size Ti

## Shell Tests (3 tests)
- [x] integration.sh: pvc_analyzer.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/storage/pvc-troubleshooter/tests/test_pvc_analyzer.py -v
bash cka/storage/pvc-troubleshooter/tests/integration.sh
bash cka/storage/pvc-troubleshooter/tests/functional.sh
bash cka/storage/pvc-troubleshooter/tests/e2e.sh

# Or via make
make offline
```

## References
- Persistent Volumes: https://kubernetes.io/docs/concepts/storage/persistent-volumes/
