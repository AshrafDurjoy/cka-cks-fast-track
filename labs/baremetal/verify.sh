#!/usr/bin/env bash
# Functional test: a type LoadBalancer Service gets an IP from the MetalLB pool and answers HTTP from a node.
# Needs the bare-metal lab cluster (kubeconfig context bm). Status: not run.
set -euo pipefail
CTX="${CTX:-bm}"
NS=bm-lb-01
k() { kubectl --context "$CTX" "$@"; }
fail() { echo "FAIL: $*" >&2; exit 1; }

k create ns "$NS" --dry-run=client -o yaml | k apply -f - >/dev/null
k -n "$NS" create deployment web --image=nginx:1.27.3 --dry-run=client -o yaml | k apply -f - >/dev/null
k -n "$NS" expose deployment web --type=LoadBalancer --port=80 --dry-run=client -o yaml | k apply -f - >/dev/null
k -n "$NS" rollout status deploy/web --timeout=120s >/dev/null || fail "web not Ready"
ip=""
for _ in $(seq 30); do
  ip="$(k -n "$NS" get svc web -o jsonpath='{.status.loadBalancer.ingress[0].ip}')"
  [[ -n "$ip" ]] && break
  sleep 2
done
[[ -n "$ip" ]] || fail "Service web got no external IP: is MetalLB running and the pool applied?"
case "$ip" in 192.168.104.24[0-9]|192.168.104.250) ;; *) fail "IP $ip is not from lab-pool";; esac
limactl shell bm-w1 -- curl -s -o /dev/null -w '%{http_code}' "http://$ip/" | grep -q 200 \
  || fail "http://$ip/ did not answer 200 from bm-w1"
echo "PASS: web is reachable at $ip from the node network"
