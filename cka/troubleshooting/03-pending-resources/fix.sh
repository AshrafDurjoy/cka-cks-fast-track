#!/usr/bin/env bash
kubectl -n s03 set resources deploy/web --requests=cpu=100m
