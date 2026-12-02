#!/usr/bin/env bash
# End to end on kind: install, apply both services, check the raw one answers, the serverless one
# scales to zero after idle and wakes on a request, and a second revision gets the canary split.
# Idle window and status fields from memory, not checked. Needs network. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=kserve-lab
"$HERE/install.sh"
kc apply -f "$HERE/isvc-raw-keda.yaml" -f "$HERE/isvc-serverless.yaml" >/dev/null
trap 'kc -n "$NS" delete inferenceservice iris-raw iris-serverless --ignore-not-found >/dev/null' EXIT
"$HERE/verify.sh"
kc -n "$NS" wait --for=condition=Ready inferenceservice/iris-serverless --timeout=300s >/dev/null

echo "waiting for scale to zero (Knative idle window, about 60 to 90 s)"
wait_for 240 bash -c "[[ -z \"\$(kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get pods -l serving.knative.dev/configuration=iris-serverless-predictor -o name)\" ]]" \
  || fail "iris-serverless did not scale to zero"
URL="$(kc -n "$NS" get inferenceservice iris-serverless -o jsonpath='{.status.url}')"
kc -n kourier-system port-forward svc/kourier 18082:80 >/dev/null 2>&1 &
PF=$!
sleep 3
start=$SECONDS
curl -fsS -H "Host: ${URL#http://}" -X POST http://127.0.0.1:18082/v1/models/iris-serverless:predict \
  -d '{"instances": [[6.8, 2.8, 4.8, 1.4]]}' >/dev/null || { kill $PF; fail "cold request failed"; }
kill $PF 2>/dev/null || true
echo "cold start took $((SECONDS - start)) s"

kc -n "$NS" patch inferenceservice iris-serverless --type merge \
  -p '{"spec":{"predictor":{"model":{"storageUri":"gs://kfserving-examples/models/sklearn/1.0/model-2"}}}}' >/dev/null
wait_for 300 bash -c "kubectl --context ${KUBE_CONTEXT:-kind-cka} -n $NS get inferenceservice iris-serverless -o jsonpath='{.status.components.predictor.traffic}' | grep -q '\"percent\":10'" \
  || fail "canary 10% split not shown in status"
pass "raw answers, serverless scales to zero and wakes, canary gets 10%"
