#!/usr/bin/env bash
# Functional for B77 on the M1: apply the generated rule to a cluster that runs kube-prometheus-stack (see observability/
# install.sh) and check Prometheus lists the four alerts. Reads Prometheus through the API server proxy, so there is no
# background process. The Prometheus service name below is from memory, check it with: kubectl -n monitoring get svc. Not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CTX="${KUBE_CONTEXT:-kind-cka}"
SVC="${PROM_SVC:-kube-prometheus-stack-prometheus}"
fail() { echo "FAIL: $1" >&2; exit 1; }
trap 'kubectl --context "$CTX" -n monitoring delete prometheusrule slo-lab-web --ignore-not-found >/dev/null' EXIT
python3 "$HERE/gen_rules.py" --name lab_web --slo 0.999 --period-days 30 \
  --errors 'sum(rate(nginx_ingress_controller_requests{status=~"5.."}[{w}]))' \
  --total 'sum(rate(nginx_ingress_controller_requests[{w}]))' | kubectl --context "$CTX" apply -f - || fail "apply"
sleep 45
rules="$(kubectl --context "$CTX" get --raw "/api/v1/namespaces/monitoring/services/${SVC}:9090/proxy/api/v1/rules")"
for a in LabWebBurnPage1h LabWebBurnPage6h LabWebBurnTicket1d LabWebBurnTicket3d; do
  grep -q "$a" <<<"$rules" || fail "Prometheus does not list alert $a"
done
echo "PASS: Prometheus loaded the four burn-rate alerts"
