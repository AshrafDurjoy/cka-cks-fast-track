#!/usr/bin/env bash
# Functional: iris-raw is Ready and answers a v1 predict call with two predictions.
# Needs install.sh and isvc-raw-keda.yaml applied. Service name pattern not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=kserve-lab
kc -n "$NS" wait --for=condition=Ready inferenceservice/iris-raw --timeout=300s >/dev/null || fail "iris-raw not Ready"
kc -n "$NS" port-forward svc/iris-raw-predictor 18081:80 >/dev/null 2>&1 &
PF=$!
trap 'kill $PF 2>/dev/null || true' EXIT
sleep 3
out="$(curl -fsS -X POST http://127.0.0.1:18081/v1/models/iris-raw:predict \
  -H 'Content-Type: application/json' -d '{"instances": [[6.8, 2.8, 4.8, 1.4], [6.0, 3.4, 4.5, 1.6]]}')" \
  || fail "predict call failed"
python3 -c "import json,sys; p=json.loads(sys.argv[1])['predictions']; assert len(p)==2, p" "$out" \
  || fail "want 2 predictions, got: $out"
pass "iris-raw answered: $out"
