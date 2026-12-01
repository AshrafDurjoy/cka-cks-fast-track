#!/usr/bin/env bash
# Integration, functional and end-to-end checks for B67 (the chooser is a pure function, so all levels
# run on any laptop): the four worked cases in design 23 give the documented answers, and the unit suite
# passes. Status: run on the build laptop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
fail() { echo "FAIL: $*" >&2; exit 1; }
trap 'find tools -name __pycache__ -type d -exec rm -r {} + 2>/dev/null || true' EXIT
run() { python3 -m tools.python.stack_choice "$@" | head -1; }
[[ "$(run)" == "engine vllm, stack deployment+gateway" ]] || fail "case 1: $(run)"
[[ "$(run --traffic bursty --scale-to-zero)" == "engine vllm, stack kserve-serverless" ]] || fail "case 2"
[[ "$(run --params-b 70 --gpus-per-replica 4 --replicas 8 --prefix-reuse 0.7)" == "engine sglang, stack llm-d" ]] || fail "case 3"
c4="$(run --params-b 405 --gpus-per-replica 16 --replicas 4 --prompt-tokens 8000 --ttft-ms 300 --team-size 8)"
[[ "$c4" == *"lws"* ]] || fail "case 4 should need LWS: $c4"
python3 -m unittest tools.python.tests.test_stack_choice >/dev/null 2>&1 || fail "unit tests"
grep -q "## Worked cases" design/23-serving-stacks.md || fail "design 23 lost its worked cases"
echo "PASS: chooser matches design 23 on all worked cases"
