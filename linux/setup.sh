#!/usr/bin/env bash
# Creates the lesson objects and prints the node that runs a web pod. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../lib/common.sh
source "$HERE/../lib/common.sh"

kc apply -f "$HERE/manifests.yaml"
kc -n lnx-01 rollout status deploy/web --timeout=120s
kc -n lnx-01 wait --for=condition=Ready pod/client --timeout=120s
kc -n lnx-01 get pods -o wide
echo
echo "Service IP: $(kc -n lnx-01 get svc web -o jsonpath='{.spec.clusterIP}')"
echo "Web pods:   $(kc -n lnx-01 get pods -l app=web -o jsonpath='{range .items[*]}{.status.podIP}@{.spec.nodeName} {end}')"
echo "Now work through linux/worksheet.md."
