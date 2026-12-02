#!/usr/bin/env bash
# End to end on the M1: load the rules into Prometheus if kube-prometheus-stack is installed
# (observability/install.sh), check them with promtool when present, then run the functional test.
# Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../lib/common.sh"
if command -v promtool >/dev/null; then
  python3 -c "import yaml,sys; d=yaml.safe_load(open(sys.argv[1])); yaml.safe_dump({'groups': d['spec']['groups']}, open(sys.argv[2],'w'))" \
    "$HERE/rules/gpu-idle.yaml" "${TMPDIR:-/tmp}/gpu-idle-rules.yaml"
  promtool check rules "${TMPDIR:-/tmp}/gpu-idle-rules.yaml" || fail "promtool rejected the rules"
fi
if kc get crd prometheusrules.monitoring.coreos.com >/dev/null 2>&1; then
  kc apply -f "$HERE/rules/gpu-idle.yaml" >/dev/null
  wait_for 120 kc -n monitoring get prometheusrule gpu-idle
fi
"$HERE/tests/functional.sh"
