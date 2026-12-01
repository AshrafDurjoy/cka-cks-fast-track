#!/usr/bin/env bash
# End-to-end: unit, integration and performance tests locally, then model server, gateway and
# functional test on kind, then cost rules. Status: not run.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
G="$ROOT/ai-infra/llm-gateway"

for t in test_gateway test_server test_perf; do python3 -W ignore "$G/tests/$t.py"; done
"$ROOT/ai-infra/llamacpp/run.sh" up
kubectl create ns ai-gw-01 --dry-run=client -o yaml | kubectl apply -f -
kubectl -n ai-gw-01 create configmap gateway-code --from-file="$G/gateway.py" --from-file="$G/server.py" \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f "$G/deploy.yaml"
"$G/tests/functional.sh"
kubectl apply -f "$G/cost-rules.yaml"
echo "e2e: PASS"
