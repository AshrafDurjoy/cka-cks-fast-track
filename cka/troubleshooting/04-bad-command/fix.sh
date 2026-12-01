#!/usr/bin/env bash
kubectl -n s04 patch deploy web --type=json -p '[{"op":"remove","path":"/spec/template/spec/containers/0/command"}]'
