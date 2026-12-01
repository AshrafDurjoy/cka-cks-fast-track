#!/usr/bin/env bash
# Reference solution: allow all egress except the node metadata endpoint. Status: not run.
set -euo pipefail
# shellcheck source-path=SCRIPTDIR source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cks}"
NS=cks-cs-02

kc -n "$NS" apply -f - <<'YAML'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-node-metadata
spec:
  podSelector: {}
  policyTypes: ["Egress"]
  egress:
    - to:
        - ipBlock:
            cidr: 0.0.0.0/0
            except:
              - 169.254.169.254/32
    - to:
        - namespaceSelector: {}
YAML
