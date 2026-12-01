#!/usr/bin/env bash
# Reference solution: helm install, upgrade, history, rollback. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
NS=cka-ca-06
CTX="${KUBE_CONTEXT:-kind-cka}"
H=(helm --kube-context "$CTX" -n "$NS")

"${H[@]}" template web "$HERE/chart" -f "$HERE/values-prod.yaml" | head -20
"${H[@]}" install web "$HERE/chart" -f "$HERE/values-prod.yaml" --wait
"${H[@]}" upgrade web "$HERE/chart" -f "$HERE/values-prod.yaml" --set image.tag=1.27.4 --wait
"${H[@]}" history web
"${H[@]}" rollback web 1 --wait
"${H[@]}" history web
"${H[@]}" get values web
