#!/usr/bin/env bash
# PASS when api has HTTP readiness and liveness probes on port 80 and is Ready. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-02

kc -n "$NS" get deploy api >/dev/null 2>&1 || fail "deployment api not found in $NS"
jp() { kc -n "$NS" get deploy api -o jsonpath="{.spec.template.spec.containers[0].$1}"; }
[[ "$(jp readinessProbe.httpGet.port)" == "80" ]] || fail "readinessProbe must be httpGet on port 80"
[[ "$(jp readinessProbe.httpGet.path)" == "/" ]] || fail "readinessProbe path must be /"
[[ "$(jp livenessProbe.httpGet.port)" == "80" ]] || fail "livenessProbe must be httpGet on port 80"
[[ "$(jp livenessProbe.initialDelaySeconds)" == "10" ]] || fail "livenessProbe initialDelaySeconds must be 10"
[[ "$(jp livenessProbe.periodSeconds)" == "15" ]] || fail "livenessProbe periodSeconds must be 15"
kc -n "$NS" rollout status deploy/api --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "api is not Ready"
pass "api has both probes and is Ready"
