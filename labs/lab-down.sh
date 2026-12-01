#!/usr/bin/env bash
# Deletes the kind cluster. Leaves Colima running unless --stop-colima is given.
# Usage: labs/lab-down.sh [--name cka] [--stop-colima]
# Status: not run
set -euo pipefail

name=cka
stop_colima=0
while (($#)); do
  case "$1" in
    --name) name=$2; shift 2 ;;
    --stop-colima) stop_colima=1; shift ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if kind get clusters 2>/dev/null | grep -qx "$name"; then
  kind delete cluster --name "$name"
else
  echo "cluster $name not found, nothing to delete"
fi

if ((stop_colima)); then
  colima stop
fi
