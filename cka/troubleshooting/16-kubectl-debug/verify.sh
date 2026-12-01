#!/usr/bin/env bash
# PASS when answer.txt holds nosh's IP and an ephemeral container was used on nosh, and crashy runs with its config mounted where the
# command expects it. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-16
ANS="$(dirname "$0")/answer.txt"

eph="$(kc -n "$NS" get pod nosh -o jsonpath='{.spec.ephemeralContainers[*].name}' 2>/dev/null || true)"
[[ -n "$eph" ]] || fail "nosh has no ephemeral container: use kubectl debug on nosh"
ip="$(kc -n "$NS" get pod nosh -o jsonpath='{.status.podIP}')"
[[ -f "$ANS" ]] || fail "write nosh's IP to $ANS"
[[ "$(sed -n 1p "$ANS" | tr -d '[:space:]')" == "$ip" ]] || fail "answer.txt does not hold nosh's IP ($ip)"

[[ "$(kc -n "$NS" get pod crashy -o jsonpath='{.status.phase}')" == Running ]] || fail "crashy is not Running yet"
[[ "$(kc -n "$NS" get pod crashy -o jsonpath='{.spec.containers[0].volumeMounts[0].mountPath}')" == /config ]] || fail "crashy should mount the config at /config, where its command reads it"
[[ "$(kc -n "$NS" get pod crashy -o jsonpath='{.status.containerStatuses[0].restartCount}')" == 0 ]] || fail "crashy still restarts: recreate it after fixing the mount path"
pass "ephemeral container used, IP $ip recorded, crashy fixed"
