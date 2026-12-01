#!/usr/bin/env bash
docker exec "${CLUSTER:-cka}-worker" systemctl start kubelet
