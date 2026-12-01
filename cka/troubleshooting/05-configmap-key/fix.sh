#!/usr/bin/env bash
kubectl -n s05 patch configmap app-config --type merge -p '{"data":{"mode":"prod"}}'
