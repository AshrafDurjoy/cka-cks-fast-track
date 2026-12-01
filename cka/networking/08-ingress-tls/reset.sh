#!/usr/bin/env bash
# Status: not run
# Removes the namespace and generated cert. RESET_ADDONS=1 also removes ingress-nginx.
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
INGRESS_NGINX_VERSION=controller-v1.12.1

kc delete ns cka-net-08 --ignore-not-found
rm -rf "$(dirname "$0")/.work"
if [[ "${RESET_ADDONS:-0}" == "1" ]]; then
  kc delete -f "https://raw.githubusercontent.com/kubernetes/ingress-nginx/${INGRESS_NGINX_VERSION}/deploy/static/provider/kind/deploy.yaml" --ignore-not-found
fi
