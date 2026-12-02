# Acceptance Criteria: HPA Scaling Lag Analyzer (B102)

**Status: not run** (requires cluster with HPAs)

## Unit Tests (16 tests)
- [x] parse_hpa extracts basic HPA info
- [x] parse_hpa extracts scaling behavior
- [x] estimate_scaling_lag calculates default lag
- [x] estimate_scaling_lag calculates aggressive behavior lag
- [x] check_hpa_issues flags CPU-only metric
- [x] check_hpa_issues flags fixed replicas
- [x] check_hpa_issues handles low max
- [x] get_recommendations suggests KEDA for queues
- [x] get_recommendations suggests prewarming for slow starts
- [x] extract_scaleup_policy extracts policies
- [x] extract_scaleup_policy handles defaults
- [x] estimate_cold_start calculates time
- [x] estimate_cold_start adds GPU overhead
- [x] analyze_hpas returns summary
- [x] parse_metric_targets extracts CPU utilization
- [x] parse_metric_targets extracts memory utilization

## Shell Tests (3 tests)
- [x] integration.sh: hpa_analyzer.py runs correctly
- [x] functional.sh: lag estimation works
- [x] e2e.sh: JSON output and multiple fixtures work

## Portable Run
```bash
# From repo root
python3 ai-infra/hpa-analyzer/tests/test_hpa_analyzer.py -v
bash ai-infra/hpa-analyzer/tests/integration.sh
bash ai-infra/hpa-analyzer/tests/functional.sh
bash ai-infra/hpa-analyzer/tests/e2e.sh

# Or via make
make offline
```

## References
- HPA behavior: https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#scaling-policies
- KEDA: https://keda.sh/
