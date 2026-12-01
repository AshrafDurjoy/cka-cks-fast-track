#!/usr/bin/env bash
kubectl -n s10 create role pod-reader --verb=get,list,watch --resource=pods
kubectl -n s10 create rolebinding app-pod-reader --role=pod-reader --serviceaccount=s10:app
