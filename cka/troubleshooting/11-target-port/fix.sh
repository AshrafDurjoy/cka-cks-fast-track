#!/usr/bin/env bash
kubectl -n s11 patch svc web --type=json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":80}]'
