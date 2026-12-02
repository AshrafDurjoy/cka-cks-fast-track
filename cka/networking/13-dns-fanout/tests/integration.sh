#!/usr/bin/env bash
# Integration for B82: unit suite, then the command line on the fixture resolver file, with and without an exists file, and the
# refusal of bad input. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_dns_fanout.py" >/dev/null 2>&1 || fail "unit tests"

out="$(python3 "$HERE/dns_fanout.py" --resolv "$HERE/fake/resolv-cluster.conf" --exists "$HERE/fake/exists.txt" api.stripe.com payments db.shop.svc example.org)"
grep -Eq '^api.stripe.com +8 +6 +2 +2$' <<<"$out" || fail "api.stripe.com row changed: $out"
grep -Eq '^payments +2 +0 +2 +no answer$' <<<"$out" || fail "payments row changed"
grep -Eq '^db.shop.svc +6 +4 +8 +no answer$' <<<"$out" || fail "db.shop.svc row changed"
grep -Eq '^example.org +8 +6 +8 +2$' <<<"$out" || fail "example.org row changed (ndots 2 must not help a one-dot name)"
grep -q 'NodeLocal' <<<"$out" || fail "fixes missing"

# without an exists file a dotless name is assumed to be a Service in the first search domain
python3 "$HERE/dns_fanout.py" --resolv "$HERE/fake/resolv-cluster.conf" payments | grep -Eq '^payments +2 +0 ' || fail "default assumption for dotless names"

if python3 "$HERE/dns_fanout.py" --resolv /no/such/file a.b >/dev/null 2>&1; then fail "missing resolv file accepted"; fi
printf 'options ndots:lots\n' > "${TMPDIR:-/tmp}/bad-resolv.$$"
if python3 "$HERE/dns_fanout.py" --resolv "${TMPDIR:-/tmp}/bad-resolv.$$" a.b >/dev/null 2>&1; then rm -f "${TMPDIR:-/tmp}/bad-resolv.$$"; fail "bad ndots accepted"; fi
rm -f "${TMPDIR:-/tmp}/bad-resolv.$$"
echo "PASS: fixture rows match the hand-worked numbers, bad input refused"
