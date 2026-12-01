#!/usr/bin/env bash
# Status: not run
# Removes the namespace. RESET_ADDONS=1 also removes NGINX Gateway Fabric and the Gateway API CRDs (scenario 10 uses them).
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
GATEWAY_API_VERSION=v1.2.1
NGF_VERSION=v1.6.1

kc delete ns cka-net-09 --ignore-not-found
if [[ "${RESET_ADDONS:-0}" == "1" ]]; then
  kc delete -f "https://raw.githubusercontent.com/nginx/nginx-gateway-fabric/${NGF_VERSION}/deploy/default/deploy.yaml" --ignore-not-found
  kc delete -f "https://raw.githubusercontent.com/nginx/nginx-gateway-fabric/${NGF_VERSION}/deploy/crds.yaml" --ignore-not-found
  kc delete -f "https://github.com/kubernetes-sigs/gateway-api/releases/download/${GATEWAY_API_VERSION}/standard-install.yaml" --ignore-not-found
fi
