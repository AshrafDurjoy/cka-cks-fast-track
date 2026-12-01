#!/usr/bin/env bash
# Deletes the namespace, the CSR and jane's local key, cert and kubeconfig. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
kc delete ns cka-ca-05 --ignore-not-found
kc delete csr jane --ignore-not-found
rm -f "$HERE/jane.key" "$HERE/jane.csr" "$HERE/jane.crt" "$HERE/jane.kubeconfig" "$HERE/ca.pem"
