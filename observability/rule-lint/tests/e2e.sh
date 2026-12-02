#!/usr/bin/env bash
# End to end for B91: lint the rules a live cluster really has.
#   kubectl get prometheusrules -A -o yaml | python3 rule_lint.py /dev/stdin
# Status: not run. Needs a cluster with the Prometheus operator (observability/install.sh). The offline part (a kubectl List
# document) is covered by a unit test. Skips with exit 0 when no cluster answers.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
if ! kubectl get --raw /readyz >/dev/null 2>&1; then echo "SKIP: no cluster answers"; exit 0; fi
if ! kubectl get crd prometheusrules.monitoring.coreos.com >/dev/null 2>&1; then echo "SKIP: PrometheusRule CRD not installed"; exit 0; fi
kubectl get prometheusrules -A -o yaml | python3 "$HERE/rule_lint.py" /dev/stdin | tail -20
echo "DONE: read the findings above; errors exit 1"
