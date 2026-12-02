#!/usr/bin/env bash
# Functional: the rendered service is accepted by a real API server under Pod Security "restricted".
# Needs the kind-cka cluster. Server-side dry run creates nothing. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"; kc delete ns gp-orders --ignore-not-found >/dev/null' EXIT

python3 "$HERE/render.py" "$OUT" name=gp-orders team=group:payments costCentre=cc-104 >/dev/null
# The namespace must exist for a dry run of the namespaced objects; create only it, for real.
python3 - "$OUT/deploy/app.yaml" > "$OUT/ns.yaml" <<'PY'
import sys, yaml
print(yaml.safe_dump(next(yaml.safe_load_all(open(sys.argv[1])))))
PY
kc apply -f "$OUT/ns.yaml" >/dev/null
out="$(kc apply --dry-run=server -f "$OUT/deploy/app.yaml" 2>&1)" || fail "API server rejected the rendered manifests: $out"
if grep -qi "warning.*violate PodSecurity" <<<"$out"; then fail "Pod Security warning: $out"; fi
if kc get crd clusterpolicies.kyverno.io >/dev/null 2>&1; then
  kc apply --dry-run=server -f "$OUT/deploy/app.yaml" >/dev/null 2>&1 || fail "Kyverno policies reject the golden path"
fi
pass "rendered golden path passes server-side dry run under restricted"
