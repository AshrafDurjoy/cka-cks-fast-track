#!/usr/bin/env bash
# Functional on the tas kind cluster: unsuspend both Jobs, wait for pods to be placed, export real pods
# and node labels, and check placement: rack-required in one rack (error if not), block-preferred in one
# block (note only). Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=kueue-tas
W="$(mktemp -d)"
trap 'rm -rf "$W"' EXIT
for j in rack-required block-preferred; do
  kc -n "$NS" patch job "$j" --type merge -p '{"spec":{"suspend":false}}' >/dev/null
done
wait_for 180 bash -c "[[ \$(kubectl --context ${KUBE_CONTEXT:-kind-tas} -n $NS get pods --field-selector=status.phase=Running -o name | wc -l) -ge 7 ]]" \
  || fail "pods did not all start (check: kubectl -n $NS get workloads)"
kc get nodes -o json | python3 -c '
import json, sys
print(json.dumps({n["metadata"]["name"]: n["metadata"]["labels"] for n in json.load(sys.stdin)["items"]}))' > "$W/nodes.json"
for j in rack-required block-preferred; do
  kc -n "$NS" get pods -l "job-name=$j" -o json | python3 -c '
import json, sys
print(json.dumps([{"name": p["metadata"]["name"], "node": p["spec"].get("nodeName")} for p in json.load(sys.stdin)["items"]]))' > "$W/$j.json"
done
python3 "$HERE/placement.py" "$W/rack-required.json" "$W/nodes.json" --required lab.example.com/topology-rack \
  || fail "rack-required pods are spread over racks"
python3 "$HERE/placement.py" "$W/block-preferred.json" "$W/nodes.json" --preferred lab.example.com/topology-block
pass "rack-required stayed in one rack; block-preferred placement printed above"
