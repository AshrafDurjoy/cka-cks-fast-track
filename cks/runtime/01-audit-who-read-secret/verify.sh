#!/usr/bin/env bash
# PASS when answer.txt names the service account that read secret db-pass, taken from the audit log. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
# shellcheck source=../_domain.sh
source "$HERE/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
WANT="system:serviceaccount:cks-rt-01:reporter"

[[ -s "$HERE/answer.txt" ]] || fail "write the service account name to $HERE/answer.txt"
got="$(tr -d '[:space:]' < "$HERE/answer.txt")"
[[ "$got" == "$WANT" ]] || fail "answer.txt says '$got'; check impersonatedUser in the audit events for secret db-pass"
cp_exec grep -q '"name":"db-pass"' /var/log/kubernetes/audit/audit.log || fail "no audit event for db-pass found; is audit logging on in kind-cks?"
pass "found the reader of db-pass in the audit log: $got"
