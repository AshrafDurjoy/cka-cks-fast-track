#!/usr/bin/env bash
# PASS when the restricted namespace rejects the bad pod and runs the hardened Deployment. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../lib/common.sh
source "$HERE/../../lib/common.sh"

[[ "$(kc get ns sec-01 -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' 2>/dev/null)" == "restricted" ]] \
  || fail "namespace sec-01 must enforce restricted (apply namespace.yaml)"
if kc apply --dry-run=server -f "$HERE/pod-bad.yaml" >/dev/null 2>&1; then
  fail "the privileged pod was accepted: Pod Security is not enforcing"
fi
kc -n sec-01 rollout status deploy/web --timeout="${VERIFY_TIMEOUT:-90}s" >/dev/null 2>&1 \
  || fail "hardened web Deployment is not running (check events: kubectl -n sec-01 get events)"
pass "restricted namespace rejects privileged pods and runs the hardened web"
