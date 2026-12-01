#!/usr/bin/env bash
kubectl -n s02 patch svc web -p '{"spec":{"selector":{"app":"web"}}}'
