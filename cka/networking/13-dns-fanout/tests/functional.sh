#!/usr/bin/env bash
# Functional for B82 on the M1: read a real pod's /etc/resolv.conf from kind cluster cka, check it has the cluster defaults the
# model assumes (ndots 5 and three search domains), then print the cost table for it. Needs pod dnsutils from
# cka/networking/11-coredns-stub-domain (setup.sh there creates it) or any pod with a shell. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CTX="${KUBE_CONTEXT:-kind-cka}"
NS="${DNS_NS:-cka-net-11}"
POD="${DNS_POD:-dnsutils}"
fail() { echo "FAIL: $1" >&2; exit 1; }
OUT="$(mktemp -d "${TMPDIR:-/tmp}/dnsfan.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT
kubectl --context "$CTX" -n "$NS" exec "$POD" -- cat /etc/resolv.conf > "$OUT/resolv.conf" || fail "cannot read resolv.conf from $NS/$POD (run cka/networking/11-coredns-stub-domain/setup.sh first)"
grep -q 'ndots:5' "$OUT/resolv.conf" || fail "this pod does not have ndots:5, so the lesson does not apply as written"
[[ "$(grep '^search' "$OUT/resolv.conf" | wc -w)" -ge 4 ]] || fail "expected at least three search domains"
python3 "$HERE/dns_fanout.py" --resolv "$OUT/resolv.conf" api.stripe.com example.org kubernetes.default || fail "tool failed on the real resolv.conf"
echo "PASS: the real resolver settings match the model; read the table above"
