#!/usr/bin/env bash
# Uninstalls the release and deletes the namespace. Status: not run.
set -euo pipefail
CTX="${KUBE_CONTEXT:-kind-cka}"
helm --kube-context "$CTX" -n cka-ca-06 uninstall web >/dev/null 2>&1 || true
kubectl --context "$CTX" delete ns cka-ca-06 --ignore-not-found
