#!/usr/bin/env bash
# Integration for B53: tracer, exporter and fake collector on localhost, plus the unit suites,
# the cardinality CLI and a YAML parse of the Collector values and rules. No cluster. Status: run on the build laptop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
fail() { echo "FAIL: $*" >&2; exit 1; }

timeout 60 python3 -W ignore observability/otel/tests/test_integration.py >/dev/null 2>&1 || fail "localhost OTLP round trip"
python3 observability/otel/tests/test_tracing.py >/dev/null 2>&1 || fail "tracing unit tests"
python3 observability/otel/tests/test_collector.py >/dev/null 2>&1 || fail "collector values tests"
python3 -m unittest tools.python.tests.test_cardinality >/dev/null 2>&1 || fail "cardinality tests"
out="$(python3 -m tools.python.cardinality method=5 code=6 request_id=100000 --budget 100)"
[[ "$out" == *"['request_id']"* ]] || fail "cardinality CLI did not drop request_id: $out"
python3 -c "import yaml; [list(yaml.safe_load_all(open(p))) for p in ('observability/otel/collector-values.yaml', 'observability/rules/cardinality.yaml')]" \
  || fail "YAML parse"
find ai-infra observability tools -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true
echo "PASS: gateway spans reach a collector; cardinality tools and configs check out"
