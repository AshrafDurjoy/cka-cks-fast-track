#!/usr/bin/env bash
# Functional for B73 on the M1: break scenario 05 (Service with no endpoints), capture evidence, check the draft
# postmortem names the service, fix it, capture again, check the draft no longer does. Needs kind cluster cka.
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SC="$ROOT/cka/troubleshooting/05-service-no-endpoints"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cka}"
OUT="$(mktemp -d "${KIROCREW_SCRATCH:-${TMPDIR:-/tmp}}/evidence-func.XXXXXX")"
trap '"$SC/reset.sh" >/dev/null 2>&1 || true; rm -rf "$OUT"' EXIT
fail() { echo "FAIL: $1" >&2; exit 1; }

latest() { find "$OUT" -mindepth 1 -maxdepth 1 -type d -name 'cka-ts-05-*' | sort | tail -1; }

"$SC/setup.sh"
python3 "$HERE/capture.py" cka-ts-05 --out "$OUT" --context "$KUBE_CONTEXT" || true
python3 "$HERE/postmortem.py" "$(latest)" > "$OUT/broken.md"
sed -n '/Services with no ready endpoints/,/Warning events/p' "$OUT/broken.md" | grep -q -- '- api' \
  || fail "draft does not name service api as having no endpoints"

sleep 1   # keep the second folder name (it ends in a timestamp) different from the first
"$SC/solution.sh"
python3 "$HERE/capture.py" cka-ts-05 --out "$OUT" --context "$KUBE_CONTEXT" || true
python3 "$HERE/postmortem.py" "$(latest)" > "$OUT/fixed.md"
if sed -n '/Services with no ready endpoints/,/Warning events/p' "$OUT/fixed.md" | grep -q -- '- api'; then
  fail "draft still reports service api after the fix"
fi
echo "PASS: evidence showed the missing endpoints, then showed them fixed"
