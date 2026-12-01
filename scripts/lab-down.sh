#!/usr/bin/env bash
set -euo pipefail
CLUSTER="${CLUSTER:-cka}"
kind delete cluster --name "$CLUSTER"
echo "Cluster deleted. Run 'colima stop' to free memory."
