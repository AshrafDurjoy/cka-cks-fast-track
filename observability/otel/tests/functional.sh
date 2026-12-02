#!/usr/bin/env bash
# Functional on kind: after install.sh, a span sent to the Collector over OTLP/HTTP is stored in Tempo.
# Needs the kind-cka cluster with observability/otel/install.sh applied. Tempo API path from memory,
# not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
kc -n otel port-forward svc/otel-opentelemetry-collector 14318:4318 >/dev/null 2>&1 &
PF1=$!
kc -n otel port-forward svc/tempo 13200:3200 >/dev/null 2>&1 &
PF2=$!
trap 'kill $PF1 $PF2 2>/dev/null || true' EXIT
sleep 3

TRACE="$(python3 -c 'import os; print(os.urandom(16).hex())')"
NOW="$(python3 -c 'import time; print(time.time_ns())')"
curl -fsS -X POST http://127.0.0.1:14318/v1/traces -H 'Content-Type: application/json' -d @- >/dev/null <<EOF
{"resourceSpans":[{"resource":{"attributes":[{"key":"service.name","value":{"stringValue":"functional-test"}}]},
 "scopeSpans":[{"spans":[{"traceId":"$TRACE","spanId":"00f067aa0ba902b7","name":"probe","kind":3,
 "startTimeUnixNano":"$NOW","endTimeUnixNano":"$NOW"}]}]}]}
EOF
wait_for 60 curl -fsS "http://127.0.0.1:13200/api/traces/$TRACE" || fail "trace $TRACE not found in Tempo"
pass "span $TRACE went Collector -> Tempo"
