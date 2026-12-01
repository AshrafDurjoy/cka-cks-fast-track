#!/usr/bin/env bash
# PASS when release web went install, upgrade, rollback and now runs 3 replicas of nginx:1.27.3. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-06
CTX="${KUBE_CONTEXT:-kind-cka}"

helm --kube-context "$CTX" -n "$NS" status web >/dev/null 2>&1 || fail "helm release web not found in $NS"
revs="$(helm --kube-context "$CTX" -n "$NS" history web -o json | python3 -c 'import json,sys; print(len(json.load(sys.stdin)))')"
(( revs >= 3 )) || fail "release web has $revs revision(s); want install, upgrade and rollback (3 or more)"
last="$(helm --kube-context "$CTX" -n "$NS" history web -o json | python3 -c 'import json,sys; print(json.load(sys.stdin)[-1]["description"])')"
[[ "$last" == *"Rollback"* ]] || fail "latest revision is '$last', want a rollback"
img="$(kc -n "$NS" get deploy web -o jsonpath='{.spec.template.spec.containers[0].image}')"
[[ "$img" == "nginx:1.27.3" ]] || fail "deployment image is $img, want nginx:1.27.3 after the rollback"
[[ "$(kc -n "$NS" get deploy web -o jsonpath='{.spec.replicas}')" == "3" ]] || fail "want 3 replicas from values-prod.yaml"
kc -n "$NS" rollout status deploy/web --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "web not rolled out"
pass "web: install, upgrade, rollback done, 3 replicas on nginx:1.27.3"
