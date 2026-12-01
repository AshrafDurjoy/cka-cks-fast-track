#!/usr/bin/env bash
# Reference solution: label a node, add node affinity (preferred) and pod anti-affinity (required). Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-06
CACHE_NODE="${CACHE_NODE:-cka-worker}"

kc label node "$CACHE_NODE" tier=cache --overwrite
kc -n "$NS" patch deploy cache --type=merge -p '{
  "spec":{"template":{"spec":{"affinity":{
    "nodeAffinity":{"preferredDuringSchedulingIgnoredDuringExecution":[
      {"weight":50,"preference":{"matchExpressions":[{"key":"tier","operator":"In","values":["cache"]}]}}]},
    "podAntiAffinity":{"requiredDuringSchedulingIgnoredDuringExecution":[
      {"labelSelector":{"matchLabels":{"app":"cache"}},"topologyKey":"kubernetes.io/hostname"}]}
  }}}}}'
kc -n "$NS" rollout status deploy/cache --timeout=120s
kc -n "$NS" get pods -l app=cache -o wide
