#!/usr/bin/env bash
# End to end on kind: two workers both report faults, one runs a "training" pod with an old checkpoint.
# With a drain budget of one node, only the free node is cordoned; the busy one waits for a checkpoint.
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
CTX="${KUBE_CONTEXT:-kind-cka}"
W="$(mktemp -d)"
trap 'kc uncordon cka-worker >/dev/null 2>&1 || true; kc uncordon cka-worker2 >/dev/null 2>&1 || true; rm -rf "$W"' EXIT
cd "$HERE"
for n in cka-worker cka-worker2; do
  python3 agent.py --node "$n" --log fake/kern.log --context "$CTX" --apply --json "$W/$n.json" >/dev/null
done
python3 -c "import json,sys; d={}; [d.update(json.load(open(p))) for p in sys.argv[1:]]; json.dump(d, open('$W/all.json','w'))" \
  "$W/cka-worker.json" "$W/cka-worker2.json"
cat > "$W/nodes.json" <<'EOF'
{"cka-worker": {"pool": "kind", "job": null, "checkpoint_age_s": null},
 "cka-worker2": {"pool": "kind", "job": "train-70b", "checkpoint_age_s": 7200}}
EOF
out="$(python3 remediate.py "$W/all.json" "$W/nodes.json" --context "$CTX" --apply --max-drain-fraction 0.5)"
[[ "$(kc get node cka-worker -o jsonpath='{.spec.unschedulable}')" == true ]] || fail "free node not cordoned"
[[ "$(kc get node cka-worker2 -o jsonpath='{.spec.unschedulable}')" != true ]] || fail "busy node cordoned before checkpoint"
grep -q 'after checkpoint (train-70b' <<<"$out" || fail "planner did not ask for a checkpoint: $out"
pass "budget and checkpoint guard held: one node drained, the training node waits"
