#!/usr/bin/env bash
# Removes the chart, our rules and the monitoring namespace. Status: not run.
set -euo pipefail
CTX="${KUBE_CONTEXT:-kind-cka}"
helm uninstall kps --kube-context "$CTX" --namespace monitoring || true
kubectl --context "$CTX" delete ns monitoring --ignore-not-found
echo "CRDs from the chart stay installed. List them: kubectl get crd | grep monitoring.coreos.com"
