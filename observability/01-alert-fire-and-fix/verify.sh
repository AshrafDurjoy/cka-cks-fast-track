#!/usr/bin/env bash
# PASS when the restart alert rule is loaded and the flaky Deployment is fixed and stable. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../lib/common.sh
source "$(dirname "$0")/../../lib/common.sh"
NS=obs-01

kc -n monitoring get prometheusrule workload-health >/dev/null 2>&1 || fail "PrometheusRule workload-health not loaded (run observability/install.sh)"
alerts="$(kc -n monitoring get prometheusrule workload-health -o jsonpath='{.spec.groups[*].rules[*].alert}')"
[[ "$alerts" == *PodRestartingOften* ]] || fail "rule PodRestartingOften is missing"
[[ -f "$(dirname "$0")/alert-fired.txt" ]] || fail "save the firing alert first: python3 -m tools.python.promq --alerts > observability/01-alert-fire-and-fix/alert-fired.txt"
grep -q PodRestartingOften "$(dirname "$0")/alert-fired.txt" || fail "alert-fired.txt does not show PodRestartingOften firing"
kc -n "$NS" rollout status deploy/flaky --timeout="${VERIFY_TIMEOUT:-60}s" >/dev/null 2>&1 || fail "flaky is not healthy yet"
waiting="$(kc -n "$NS" get pods -l app=flaky -o jsonpath='{.items[*].status.containerStatuses[*].state.waiting.reason}')"
[[ -z "$waiting" ]] || fail "flaky containers still waiting: $waiting"
pass "alert was captured firing, the cause is fixed, flaky is stable (the alert resolves after its 10m window)"
