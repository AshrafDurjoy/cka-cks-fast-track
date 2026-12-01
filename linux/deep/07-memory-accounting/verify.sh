#!/usr/bin/env bash
# PASS when grower is running with a limit that fits its memory (at least 128Mi), filler is untouched (same 128Mi limit, no
# restarts) and memstat reads filler as cache heavy. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=lnx-deep-07

limit_mi() { kc -n "$NS" get pod "$1" -o jsonpath='{.spec.containers[0].resources.limits.memory}'; }

[[ "$(kc -n "$NS" get pod grower -o jsonpath='{.status.phase}')" == Running ]] || fail "grower is not Running"
[[ "$(kc -n "$NS" get pod grower -o jsonpath='{.status.containerStatuses[0].restartCount}')" == 0 ]] || fail "grower has restarted: recreate it after fixing the limit"
case "$(limit_mi grower)" in 128Mi | 256Mi | 512Mi | 1Gi) ;; *) fail "grower limit is $(limit_mi grower); it needs room for about 60 MB plus the shell, at least 128Mi" ;; esac
[[ "$(limit_mi filler)" == 128Mi ]] || fail "filler was changed; it had no problem"
[[ "$(kc -n "$NS" get pod filler -o jsonpath='{.status.containerStatuses[0].restartCount}')" == 0 ]] || fail "filler restarted"

TMP="$(mktemp -d "${TMPDIR:-/tmp}/memlab.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
"$HERE/snapshot.sh" filler "$TMP" >/dev/null
python3 "$HERE/memstat.py" "$TMP" | grep -q 'not a leak' || fail "memstat does not read filler as cache heavy; wait for the file write to finish"
pass "grower fits its limit, filler was left alone and is only page cache"
