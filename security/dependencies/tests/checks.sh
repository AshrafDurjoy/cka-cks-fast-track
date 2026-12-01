#!/usr/bin/env bash
# Integration, functional and end to end for B72 (no network, no installs):
#  integration: CLI on a good and a bad fixture repo (exit codes and messages), unit suite
#  functional:  every rule fires on its own bad fixture
#  end to end:  this repository passes its own checker
# Status: run on the build laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
fail() { echo "FAIL: $*" >&2; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf "$W"; find "$HERE" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
HASH="--hash=sha256:$(printf '0%.0s' $(seq 1 64))"
mkdir -p "$W/good/.github/workflows" "$W/bad/.github/workflows"
printf 'requests==2.32.3 %s\n' "$HASH" > "$W/good/requirements.txt"
printf '{}' > "$W/good/package.json"; printf '{}' > "$W/good/package-lock.json"
printf 'ignore-scripts=true\nmin-release-age=7\n' > "$W/good/.npmrc"
printf 'permissions:\n  id-token: write\njobs: {d: {steps: [{run: aws sts get-caller-identity}]}}\n' > "$W/good/.github/workflows/d.yml"

printf 'requests==2.32.3\n' > "$W/bad/requirements.txt"
printf '{}' > "$W/bad/package.json"
printf 'min-release-age=0\n' > "$W/bad/.npmrc"
printf '[tool.uv]\n' > "$W/bad/pyproject.toml"
# shellcheck disable=SC2016  # literal GitHub expression in the fixture
printf 'jobs: {d: {steps: [{run: "echo ${{ secrets.PROD_KUBECONFIG }}"}]}}\n' > "$W/bad/.github/workflows/d.yml"

python3 "$HERE/check_deps.py" "$W/good" >/dev/null || fail "good fixture failed"
if python3 "$HERE/check_deps.py" "$W/bad" > "$W/out"; then fail "bad fixture passed"; fi
for want in "has no --hash" "without a lockfile" "ignore-scripts=true" "min-release-age" "exclude-newer" \
            "long-lived credential secrets.PROD_KUBECONFIG" "id-token: write"; do
  grep -qF "$want" "$W/out" || fail "rule did not fire: $want"
done
python3 "$HERE/tests/test_check_deps.py" >/dev/null 2>&1 || fail "unit tests"
echo "integration and functional: PASS (7 rules fire on the bad fixture)"
python3 "$HERE/check_deps.py" "$ROOT" >/dev/null || fail "this repository fails its own checker"
echo "end to end: PASS (this repository passes)"
