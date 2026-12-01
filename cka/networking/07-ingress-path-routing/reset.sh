#!/usr/bin/env bash
# Status: not run
# Removes the namespace. Set RESET_ADDONS=1 to also remove ingress-nginx (scenario 08 uses it too).
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
INGRESS_NGINX_VERSION=controller-v1.12.1

kc delete ns cka-net-07 --ignore-not-found
if [[ "${RESET_ADDONS:-0}" == "1" ]]; then
  kc delete -f "https://raw.githubusercontent.com/kubernetes/ingress-nginx/${INGRESS_NGINX_VERSION}/deploy/static/provider/kind/deploy.yaml" --ignore-not-found
fi
