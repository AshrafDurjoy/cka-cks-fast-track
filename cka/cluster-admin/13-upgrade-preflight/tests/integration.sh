#!/usr/bin/env bash
# Integration for B85: unit suite, then the command line on the fixtures: removed APIs at several targets, static pods before and
# after v1.37, clean inputs, and refusal of bad input. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_preflight.py" >/dev/null 2>&1 || fail "unit tests"

rc=0; out="$(python3 "$HERE/preflight.py" --manifests "$HERE/fake/manifests" --target 1.37)" || rc=$?
[[ $rc -eq 1 ]] || fail "removed APIs should exit 1, got $rc"
grep -q 'REMOVED   CronJob/nightly-report uses batch/v1beta1, removed in 1.25: use batch/v1' <<<"$out" || fail "cronjob line: $out"
grep -q 'REMOVED   PodDisruptionBudget/web uses policy/v1beta1' <<<"$out" || fail "pdb line"
grep -q 'REMOVED   HorizontalPodAutoscaler/web uses autoscaling/v2beta2, removed in 1.26' <<<"$out" || fail "hpa line"
if grep -qE 'current-ingress|not-a-core-api' <<<"$out"; then fail "a current or custom API was flagged"; fi

# target 1.25: the HPA v2beta2 is still served, the other two are gone
out="$(python3 "$HERE/preflight.py" --manifests "$HERE/fake/manifests" --target 1.25 || true)"
grep -q 'CronJob/nightly-report' <<<"$out" || fail "1.25 should flag the cronjob"
if grep -q 'HorizontalPodAutoscaler' <<<"$out"; then fail "1.25 should not flag HPA v2beta2"; fi

rc=0; out="$(python3 "$HERE/preflight.py" --static-pods "$HERE/fake/static-pods" --target 1.37)" || rc=$?
[[ $rc -eq 1 ]] || fail "static pod with Secret and ConfigMap should exit 1 at 1.37, got $rc"
grep -q 'references Secret/forwarder-tls' <<<"$out" || fail "secret reference missing"
grep -q 'references ConfigMap/forwarder-config' <<<"$out" || fail "configmap reference missing"
[[ "$(grep -c '^STATIC' <<<"$out")" -eq 2 ]] || fail "expected exactly 2 findings (the hostPath volume must not count)"
if grep -q '/var/log/kubernetes/audit' <<<"$out"; then fail "a hostPath volume was flagged"; fi

python3 "$HERE/preflight.py" --static-pods "$HERE/fake/static-pods" --target 1.36 | grep -q 'not checked' || fail "1.36 should skip the static pod check"
python3 "$HERE/preflight.py" --static-pods "$HERE/fake/static-pods" --target 1.36 >/dev/null || fail "1.36 static check should exit 0"
python3 "$HERE/preflight.py" --static-pods "$HERE/fake/static-pods-clean" --target 1.37 | grep -q 'No API object references' || fail "kubeadm shaped pod should be clean"

if python3 "$HERE/preflight.py" --target 1.37 >/dev/null 2>&1; then fail "no directory given accepted"; fi
if python3 "$HERE/preflight.py" --manifests "$HERE/fake/manifests" --target latest >/dev/null 2>&1; then fail "bad target accepted"; fi
if python3 "$HERE/preflight.py" --manifests /no/such/dir --target 1.37 >/dev/null 2>&1; then fail "missing directory accepted"; fi
echo "PASS: removed APIs and v1.37 static pod references are found where planted and nowhere else"
