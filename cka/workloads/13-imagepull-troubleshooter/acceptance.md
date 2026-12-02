# Acceptance Criteria: ImagePull Troubleshooter (B111)

**Status: not run** (requires cluster with pods)

## Unit Tests (15 tests)
- [x] parse_image full image
- [x] parse_image short name
- [x] parse_image private registry
- [x] parse_image digest
- [x] get_container_status ImagePullBackOff
- [x] get_container_status ErrImagePull
- [x] diagnose_pull_error wrong tag
- [x] diagnose_pull_error auth required
- [x] diagnose_pull_error rate limit
- [x] diagnose_pull_error not found
- [x] get_recommendations tag not found
- [x] get_recommendations auth required
- [x] get_recommendations rate limit
- [x] has_pull_secrets true
- [x] has_pull_secrets false

## Shell Tests (3 tests)
- [x] integration.sh: imagepull_analyzer.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/workloads/13-imagepull-troubleshooter/tests/test_imagepull_analyzer.py -v
bash cka/workloads/13-imagepull-troubleshooter/tests/integration.sh
bash cka/workloads/13-imagepull-troubleshooter/tests/functional.sh
bash cka/workloads/13-imagepull-troubleshooter/tests/e2e.sh

# Or via make
make offline
```

## References
- Debugging Images: https://kubernetes.io/docs/concepts/containers/images/
