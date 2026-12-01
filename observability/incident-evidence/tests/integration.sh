#!/usr/bin/env bash
# Integration for B73: unit suites, then capture.py CLI against a fake kubectl on PATH, then postmortem.py on the
# folder it wrote, then a tamper check. No cluster. Status: run on the work Mac.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail() { echo "FAIL: $1" >&2; exit 1; }
SCRATCH="$(mktemp -d "${KIROCREW_SCRATCH:-${TMPDIR:-/tmp}}/evidence.XXXXXX")"
trap 'rm -rf "$SCRATCH"' EXIT

python3 "$HERE/tests/test_capture.py" >/dev/null 2>&1 || fail "capture unit tests"
python3 "$HERE/tests/test_postmortem.py" >/dev/null 2>&1 || fail "postmortem unit tests"

mkdir -p "$SCRATCH/bin"
cat > "$SCRATCH/bin/kubectl" <<'FAKE'
#!/usr/bin/env bash
echo "$*" >> "${FAKE_LOG:?}"
case "$*" in
  *"get pods"*"-o json"*) echo '{"items":[{"metadata":{"name":"api-1"},"status":{"containerStatuses":[{"restartCount":4}]}}]}' ;;
  *"get pods"*) printf 'NAME READY STATUS RESTARTS AGE\napi-1 0/1 CrashLoopBackOff 4 5m\n' ;;
  *"get endpointslices"*) printf 'NAME ADDRESSTYPE PORTS ENDPOINTS AGE\napi-x7k2p IPv4 8080 <unset> 5m\n' ;;
  *"get events"*) printf 'LAST SEEN TYPE REASON OBJECT MESSAGE\n2m Warning BackOff pod/api-1 Back-off restarting failed container\n' ;;
  *) echo "ok" ;;
esac
FAKE
chmod +x "$SCRATCH/bin/kubectl"
export FAKE_LOG="$SCRATCH/calls.log"
PATH="$SCRATCH/bin:$PATH" python3 "$HERE/capture.py" shop --out "$SCRATCH/out" >/dev/null || fail "capture CLI"

# every call must be a read verb, none may mention secrets
if grep -Eq '^(delete|apply|patch|exec|edit|scale|create) ' "$FAKE_LOG"; then fail "capture made a write call"; fi
if grep -qi secret "$FAKE_LOG"; then fail "capture touched secrets"; fi
grep -q -- '--previous' "$FAKE_LOG" || fail "no previous logs requested for the restarted pod"

FOLDER="$(find "$SCRATCH/out" -mindepth 1 -maxdepth 1 -type d | head -1)"
[[ -f "$FOLDER/manifest.json" ]] || fail "no manifest"
python3 "$HERE/postmortem.py" "$FOLDER" > "$SCRATCH/pm.md"
grep -q 'CrashLoopBackOff' "$SCRATCH/pm.md" || fail "draft misses the crashing pod"
grep -q 'Services with no ready endpoints' "$SCRATCH/pm.md" || fail "draft misses the endpoints section"
grep -q 'All files match' "$SCRATCH/pm.md" || fail "fresh capture should pass the integrity check"

echo "tampered" >> "$FOLDER/events.txt"
python3 "$HERE/postmortem.py" "$FOLDER" | grep -q 'CHANGED SINCE CAPTURE' || fail "tampering not flagged"

# a bad namespace must be refused before kubectl runs
: > "$FAKE_LOG"
if PATH="$SCRATCH/bin:$PATH" python3 "$HERE/capture.py" 'x;id' --out "$SCRATCH/out2" >/dev/null 2>&1; then fail "bad namespace accepted"; fi
[[ ! -s "$FAKE_LOG" ]] || fail "kubectl ran for a bad namespace"
echo "PASS: capture, postmortem draft, tamper check and refusals agree"
