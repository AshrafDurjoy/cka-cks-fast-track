#!/usr/bin/env bash
sleep "${CHECK_WAIT:-2}"
[ -n "$(kubectl -n s02 get endpoints web -o jsonpath='{.subsets[*].addresses[*].ip}')" ]
