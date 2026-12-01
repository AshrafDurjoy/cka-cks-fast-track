#!/usr/bin/env bash
# Reference fix: correct the label typo in the allow policy. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-13

kc -n "$NS" get pods --show-labels
kc -n "$NS" patch networkpolicy allow-client-to-web --type=json \
  -p '[{"op":"replace","path":"/spec/ingress/0/from/0/podSelector/matchLabels","value":{"role":"client"}}]'
kc -n "$NS" describe networkpolicy allow-client-to-web
