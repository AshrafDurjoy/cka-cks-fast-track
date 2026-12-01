#!/usr/bin/env bash
# Installs a pinned Argo CD into namespace argocd and applies the root app. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=versions.env
source "$here/versions.env"
CTX="${KUBE_CONTEXT:-kind-cka}"

if [[ -z "${ARGOCD_VERSION:-}" ]]; then
  echo "Set ARGOCD_VERSION in gitops/argocd/versions.env first (for example v2.x.y; never 'stable')." >&2
  exit 1
fi
kubectl --context "$CTX" create namespace argocd --dry-run=client -o yaml | kubectl --context "$CTX" apply -f -
kubectl --context "$CTX" -n argocd apply --server-side \
  -f "https://raw.githubusercontent.com/argoproj/argo-cd/${ARGOCD_VERSION}/manifests/install.yaml"
kubectl --context "$CTX" -n argocd rollout status deploy/argocd-server --timeout=300s
echo "Add read access to the private repo before applying the root app (gitops/README.md, step 3)."
echo "Then: kubectl --context $CTX apply -f $here/root-app.yaml"
echo "UI: kubectl --context $CTX -n argocd port-forward svc/argocd-server 8443:443"
echo "Initial admin password: kubectl --context $CTX -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d"
