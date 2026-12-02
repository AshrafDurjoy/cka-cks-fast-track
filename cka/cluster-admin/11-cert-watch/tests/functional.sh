#!/usr/bin/env bash
# Functional for B83 on the M1: run the real `kubeadm certs check-expiration` on the lab control plane (labs/kubeadm, started with
# labs/kubeadm/up.sh) through the checker. A fresh kubeadm cluster has certificates close to 365 days out, so the expected result is
# "all ok"; the test then moves the clock forward 340 days to prove the checker would have warned. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SSH="$ROOT/labs/kubeadm/ssh.sh"
fail() { echo "FAIL: $1" >&2; exit 1; }
OUT="$(mktemp -d "${TMPDIR:-/tmp}/certwatch.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT
"$SSH" k8s-cp -- sudo kubeadm certs check-expiration > "$OUT/check.txt" 2>/dev/null || fail "kubeadm certs check-expiration failed on k8s-cp (is the kubeadm lab up?)"
rc=0; python3 "$HERE/cert_watch.py" kubeadm < "$OUT/check.txt" > "$OUT/now.txt" || rc=$?
[[ $rc -eq 0 ]] || fail "a fresh lab should have no certificate near expiry, got exit $rc: $(cat "$OUT/now.txt")"
later="$(python3 -c 'from datetime import datetime, timedelta, timezone; print((datetime.now(timezone.utc) + timedelta(days=340)).strftime("%Y-%m-%dT%H:%M:%SZ"))')"
rc=0; python3 "$HERE/cert_watch.py" kubeadm --now "$later" < "$OUT/check.txt" > /dev/null || rc=$?
[[ $rc -ge 1 ]] || fail "340 days on, the client certificates should raise a warning"
echo "PASS: real kubeadm output parses, is clean today, and warns 340 days on"
