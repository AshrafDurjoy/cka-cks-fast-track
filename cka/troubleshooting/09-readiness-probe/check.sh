#!/usr/bin/env bash
kubectl -n s09 rollout status deploy/web --timeout="${CHECK_TIMEOUT:-60}s"
