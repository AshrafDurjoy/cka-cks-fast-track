#!/usr/bin/env bash
kubectl -n s01 wait --for=condition=Available deploy/web --timeout="${CHECK_TIMEOUT:-60}s"
