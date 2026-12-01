#!/usr/bin/env bash
# Check that container images have an arm64 build, for the M1 Mac. Status: not run.
# Usage:
#   tools/check-arm64.sh --list            list pinned images found in the repo (no network)
#   tools/check-arm64.sh --repo            check every image found in the repo
#   tools/check-arm64.sh --cluster         check every image running in the current kube context
#   tools/check-arm64.sh IMAGE [IMAGE...]  check named images
# Output: "<image> yes|no|error" per line. Exit 1 if any image is no or error.
# Needs docker (Colima) for checks; docker manifest inspect reads the registry, it pulls nothing.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

repo_images() {
  grep -rhoE "(image:|--image[= ]|IMAGE=|_IMAGE=)[ \"']*[a-z0-9][a-zA-Z0-9./_-]*:[A-Za-z0-9._-]+(@sha256:[a-f0-9]{64})?" \
    --include='*.yaml' --include='*.yml' --include='*.sh' --include='*.env' "$ROOT" 2>/dev/null \
    | sed -E "s/^(image:|--image[= ]|[A-Z_]*IMAGE=)[ \"']*//" \
    | sort -u
}

has_arm64() {
  local img="$1" out
  if ! out="$(docker manifest inspect "$img" 2>/dev/null)"; then
    echo "$img error"; return 1
  fi
  if printf '%s' "$out" | tr -d ' \n' | grep -q '"architecture":"arm64"'; then
    echo "$img yes"; return 0
  fi
  echo "$img no"; return 1
}

check_all() {
  local rc=0 img
  for img in "$@"; do
    has_arm64 "$img" || rc=1
  done
  return "$rc"
}

case "${1:-}" in
  --list)
    repo_images | while read -r img; do
      case "$img" in
        *:latest) echo "$img UNPINNED" ;;
        *) echo "$img" ;;
      esac
    done
    ;;
  --repo)
    # shellcheck disable=SC2046
    check_all $(repo_images)
    ;;
  --cluster)
    # shellcheck disable=SC2046
    check_all $(kubectl get pods -A -o jsonpath='{range .items[*]}{range .spec.containers[*]}{.image}{"\n"}{end}{end}' | sort -u)
    ;;
  ""|-h|--help)
    sed -n '2,9p' "$0"
    ;;
  *)
    check_all "$@"
    ;;
esac
