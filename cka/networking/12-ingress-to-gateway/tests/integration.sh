#!/usr/bin/env bash
# Integration for B81: unit suites, the audit and the converter on a mixed fixture (a web Ingress with TLS, redirect and a policy
# annotation, a docs Ingress with a rewrite, an Ingress with a snippet, a canary, another controller), and a check that the output
# is valid YAML with the expected objects and no annotation values. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
SCRATCH="$(mktemp -d "${TMPDIR:-/tmp}/ing2gw.XXXXXX")"
trap 'rm -rf "$SCRATCH"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
python3 "$HERE/tests/test_ingress_audit.py" >/dev/null 2>&1 || fail "audit tests"
python3 "$HERE/tests/test_converter.py" >/dev/null 2>&1 || fail "converter tests"

rc=0; python3 "$HERE/ingress_audit.py" "$HERE/fake/ingresses.json" > "$SCRATCH/audit.txt" || rc=$?
[[ $rc -eq 1 ]] || fail "audit should exit 1 (a snippet blocks), got $rc"
grep -q 'BLOCKER shop/admin' "$SCRATCH/audit.txt" || fail "snippet Ingress not a blocker"
grep -q 'POLICY  shop/web: .*proxy-body-size' "$SCRATCH/audit.txt" || fail "policy annotation not listed"
grep -q 'more_set_headers' "$SCRATCH/audit.txt" && fail "an annotation value leaked into the audit"

rc=0; python3 "$HERE/converter.py" --gateway-class envoy "$HERE/fake/ingresses.json" > "$SCRATCH/out.yaml" 2> "$SCRATCH/err.txt" || rc=$?
[[ $rc -eq 1 ]] || fail "converter should exit 1 (some Ingresses skipped), got $rc"
grep -q 'SKIPPED shop/admin' "$SCRATCH/err.txt" || fail "snippet Ingress not skipped"
grep -q 'SKIPPED shop/web-canary' "$SCRATCH/err.txt" || fail "canary not skipped"
grep -q 'SKIPPED shop/other' "$SCRATCH/err.txt" || fail "other controller not skipped"
grep -q 'WARNING shop/web: .*proxy-body-size' "$SCRATCH/err.txt" || fail "policy warning missing"
python3 - "$SCRATCH/out.yaml" <<'PY' || fail "converted objects are not what was expected"
import sys, yaml
docs = list(yaml.safe_load_all(open(sys.argv[1])))
kinds = sorted(d["kind"] for d in docs)
assert kinds == ["Gateway", "HTTPRoute", "HTTPRoute", "HTTPRoute"], kinds
names = sorted(d["metadata"]["name"] for d in docs if d["kind"] == "HTTPRoute")
assert names == ["docs", "web", "web-redirect"], names
docs_route = [d for d in docs if d["metadata"]["name"] == "docs"][0]
assert docs_route["spec"]["rules"][0]["filters"][0]["type"] == "URLRewrite"
text = open(sys.argv[1]).read()
assert "more_set_headers" not in text and "20m" not in text, "an annotation value leaked"
PY
if python3 "$HERE/converter.py" "$HERE/fake/ingresses.json" >/dev/null 2>&1; then fail "missing --gateway-class accepted"; fi
echo '[]' | python3 "$HERE/ingress_audit.py" >/dev/null 2>&1 && fail "bad input accepted to the audit"
echo "PASS: audit and converter agree on the mixed fixture, values stay out of the output"
