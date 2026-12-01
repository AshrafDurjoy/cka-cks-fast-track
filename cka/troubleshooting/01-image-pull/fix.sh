#!/usr/bin/env bash
kubectl -n s01 set image deploy/web nginx=nginx:1.27
