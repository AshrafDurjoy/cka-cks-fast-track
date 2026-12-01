#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-09

kc -n "$NS" apply -f - <<YAML
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: web-gw
spec:
  gatewayClassName: nginx
  listeners:
    - name: http
      protocol: HTTP
      port: 80
      hostname: gw.acme.local
      allowedRoutes:
        namespaces:
          from: Same
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: web-route
spec:
  parentRefs:
    - name: web-gw
      sectionName: http
  hostnames:
    - gw.acme.local
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /alpha
      backendRefs:
        - name: alpha
          port: 80
    - matches:
        - path:
            type: PathPrefix
            value: /beta
      backendRefs:
        - name: beta
          port: 80
YAML
kc -n "$NS" wait --for=condition=Programmed gateway/web-gw --timeout=120s
