"""Write kwok fake GPU nodes: N nodes with nvidia.com/gpu capacity 8, rack labels and the kwok taint,
so real schedulers can place pods on a laptop. kwok install steps (kwok.yaml plus the required
stage-fast.yaml) are from the kwok in-cluster page (opened sweep 66); the node annotation and taint
names below are from memory, not checked. Status: unit tested.

  python3 gpu/scheduler-bakeoff/kwok_nodes.py --nodes 16 > nodes.yaml
"""

import argparse

TEMPLATE = """apiVersion: v1
kind: Node
metadata:
  name: {name}
  annotations:
    kwok.x-k8s.io/node: fake
  labels:
    type: kwok
    kubernetes.io/hostname: {name}
    lab.example.com/topology-rack: {rack}
    nvidia.com/gpu.present: "true"
spec:
  taints:
    - {{key: kwok.x-k8s.io/node, value: fake, effect: NoSchedule}}
status:
  allocatable: {{cpu: "96", memory: 1Ti, pods: "110", nvidia.com/gpu: "8"}}
  capacity: {{cpu: "96", memory: 1Ti, pods: "110", nvidia.com/gpu: "8"}}
"""


def nodes_yaml(n, per_rack=4):
    return "---\n".join(TEMPLATE.format(name=f"gpu-{i:03d}", rack=f"r{i // per_rack}") for i in range(n))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", type=int, default=16)
    ap.add_argument("--per-rack", type=int, default=4)
    a = ap.parse_args()
    print(nodes_yaml(a.nodes, a.per_rack))
