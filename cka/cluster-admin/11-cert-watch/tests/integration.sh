#!/usr/bin/env bash
# Integration for B83: unit suite, then the command line on the kubeadm and cert-manager fixtures at a fixed time (so the numbers do
# not drift), exit codes, and refusal of bad input. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
NOW="2026-12-01T21:30:00Z"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_cert_watch.py" >/dev/null 2>&1 || fail "unit tests"

rc=0; out="$(python3 "$HERE/cert_watch.py" kubeadm --now "$NOW" < "$HERE/fake/kubeadm-check-expiration.txt")" || rc=$?
[[ $rc -eq 2 ]] || fail "kubeadm fixture should exit 2, got $rc"
grep -q 'EXPIRED  controller-manager.conf: expired 1 days ago' <<<"$out" || fail "expired row changed: $out"
grep -q 'CRITICAL admin.conf: 7 days left' <<<"$out" || fail "critical row changed"
grep -q 'WARNING  apiserver-etcd-client: 19 days left' <<<"$out" || fail "warning row changed"
grep -q 'kubeadm certs renew all' <<<"$out" || fail "renew hint missing"
if grep -q 'front-proxy-ca' <<<"$out"; then fail "a healthy CA was listed"; fi

rc=0; out="$(python3 "$HERE/cert_watch.py" certmanager --now "$NOW" < "$HERE/fake/certificates.json")" || rc=$?
[[ $rc -eq 1 ]] || fail "cert-manager fixture should exit 1, got $rc"
grep -q 'shop/old: 18 days left (renewal time has passed' <<<"$out" || fail "overdue renewal missing"
grep -q 'shop/api: .* (not Ready)' <<<"$out" || fail "not Ready missing"
if grep -q 'shop/fine' <<<"$out"; then fail "a healthy certificate was listed"; fi

# a later clock must raise the level: the same kubeadm file two weeks on
rc=0; python3 "$HERE/cert_watch.py" kubeadm --now "2026-12-15T21:30:00Z" < "$HERE/fake/kubeadm-check-expiration.txt" >/dev/null || rc=$?
[[ $rc -eq 2 ]] || fail "later clock should still be critical, got $rc"
wide="$(python3 "$HERE/cert_watch.py" kubeadm --now "2026-12-01T21:30:00Z" --warning-days 400 < "$HERE/fake/kubeadm-check-expiration.txt" || true)"
grep -q 'apiserver: ' <<<"$wide" || fail "a wider warning window should list apiserver"

if echo 'error: could not read the config' | python3 "$HERE/cert_watch.py" kubeadm >/dev/null 2>&1; then fail "text without a table accepted"; fi
if echo '[]' | python3 "$HERE/cert_watch.py" certmanager >/dev/null 2>&1; then fail "a bare list accepted"; fi
if python3 "$HERE/cert_watch.py" kubeadm --now notatime < "$HERE/fake/kubeadm-check-expiration.txt" >/dev/null 2>&1; then fail "bad --now accepted"; fi
echo "PASS: kubeadm and cert-manager fixtures give the expected levels and exit codes"
