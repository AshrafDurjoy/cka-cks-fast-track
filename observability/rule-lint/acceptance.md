# Acceptance for B91 (rule lint)

Tick each line after you run it on your own Mac.

- [ ] `python3 observability/rule-lint/tests/test_rule_lint.py` ends with OK.
- [ ] `python3 observability/rule-lint/rule_lint.py observability/rule-lint/fake/bad.yaml` shows 2 errors and 7 warnings and exits 1.
- [ ] `python3 observability/rule-lint/rule_lint.py --strict observability/rule-lint/fake/good.yaml` shows 0 and 0 and exits 0.
- [ ] You can say why `kube_pod_container_status_last_terminated_reason` alone keeps firing after the restart.
- [ ] You can say why a raw `_total` counter in an alert is almost never what you want.
- [ ] On a cluster with the operator: `bash observability/rule-lint/tests/e2e.sh` lints the live rules (not run here).
