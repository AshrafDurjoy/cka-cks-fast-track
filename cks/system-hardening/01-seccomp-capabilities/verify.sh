#!/usr/bin/env bash
# PASS when worker runs with RuntimeDefault seccomp, no privilege escalation and all capabilities dropped. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
NS=cks-sh-01

jp() { kc -n "$NS" get deploy worker -o jsonpath="$1"; }
seccomp="$(jp '{.spec.template.spec.securityContext.seccompProfile.type}{.spec.template.spec.containers[0].securityContext.seccompProfile.type}')"
[[ "$seccomp" == *RuntimeDefault* || "$seccomp" == *Localhost* ]] || fail "worker has no seccomp profile (want RuntimeDefault)"
[[ "$(jp '{.spec.template.spec.containers[0].securityContext.allowPrivilegeEscalation}')" == "false" ]] || fail "allowPrivilegeEscalation must be false"
[[ "$(jp '{.spec.template.spec.containers[0].securityContext.capabilities.drop}')" == *ALL* ]] || fail "capabilities must drop ALL"
[[ "$(jp '{.spec.template.spec.containers[0].securityContext.privileged}')" != "true" ]] || fail "worker is still privileged"
kc -n "$NS" rollout status deploy/worker --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "worker is not running"
pod="$(kc -n "$NS" get pod -l app=worker -o jsonpath='{.items[0].metadata.name}')"
mode="$(kc -n "$NS" exec "$pod" -- grep Seccomp: /proc/1/status 2>/dev/null | awk '{print $2}')"
[[ "$mode" == "2" ]] || fail "process 1 Seccomp mode is '$mode', want 2 (filter)"
pass "worker runs under a seccomp filter with no extra capabilities"
