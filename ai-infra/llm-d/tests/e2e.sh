#!/usr/bin/env bash
# End to end: unit, hit-rate and HTTP tests, then the two pools and router on kind, then the functional
# test. Status: not run. Needs the model from ai-infra/llamacpp in a PVC named models in ai-llmd-01.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"

python3 "$HERE/tests/test_router.py"
python3 "$HERE/tests/test_hitrate.py"
python3 -W ignore "$HERE/tests/test_server.py"
kubectl create ns ai-llmd-01 --dry-run=client -o yaml | kubectl apply -f -
kubectl -n ai-llmd-01 create configmap router-code --from-file="$HERE/router.py" --from-file="$HERE/server.py" \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f "$HERE/deploy.yaml"
kubectl -n ai-llmd-01 rollout status deploy/pool-a deploy/pool-b --timeout=600s
"$HERE/tests/functional.sh"
echo "e2e: PASS"
