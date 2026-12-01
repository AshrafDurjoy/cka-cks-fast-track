#!/usr/bin/env bash
kubectl -n s03 rollout status deploy/web --timeout="${CHECK_TIMEOUT:-60}s"
