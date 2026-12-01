#!/usr/bin/env bash
# Shared helpers for scenario and lab scripts. Source it, do not run it.
# Status: not run.

# kc runs kubectl against the scenario context, never the current one.
kc() {
  kubectl --context "${KUBE_CONTEXT:-kind-cka}" "$@"
}

pass() {
  echo "PASS${1:+: $1}"
  exit 0
}

fail() {
  echo "FAIL: $1" >&2
  exit 1
}

# ensure_ns creates a namespace if it does not exist.
ensure_ns() {
  kc get ns "$1" >/dev/null 2>&1 || kc create ns "$1" >/dev/null
}

# wait_for <seconds> <command...> retries a command until it succeeds or times out.
wait_for() {
  local timeout=$1
  shift
  local end=$((SECONDS + timeout))
  until "$@" >/dev/null 2>&1; do
    if ((SECONDS >= end)); then
      return 1
    fi
    sleep 2
  done
}
