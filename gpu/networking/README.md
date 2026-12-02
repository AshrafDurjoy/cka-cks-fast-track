# GPU networking for training

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: steps 1 to 4 (Python, kind with Multus). RDMA, GPUDirect and DRANET need paid GPU nodes; see docs/m1-free-path.md. Namespace: `gpu-networking`.

## Why

Large training jobs are network bound as often as compute bound. Lab, neocloud and trading-firm ads ask for InfiniBand, RoCE, RDMA and NCCL debugging. This module gives you the model, the words and a small hands-on lab.

## Steps

1. **Read `concepts.md`.** Learn the speed layers (NVLink, PCIe, InfiniBand or RoCE, TCP) and the words RDMA, GPUDirect, SR-IOV, Multus, DRANET, NCCL.
2. **Run the model.** `python3 -m tools.python.allreduce --gb 2 --ranks 64 --link-gbps 50 --slow-gbps 5`. Change the slow link and the compute time; see when the network dominates.
3. **Check a placement.** Write a rank-to-node JSON and run `python3 gpu/networking/topology_check.py placement.json gpu/networking/fake-nodes.json --same-rack`.
4. **Second network on kind.** `gpu/networking/tests/e2e.sh` installs Multus, adds the `fabric` bridge network and two rank pods, and runs `multus/verify.sh`.
5. **Read the paid version.** `claim-gpu-nic.yaml` asks DRA for a GPU and an RDMA NIC on one PCIe root. On a paid cluster with DRANET, apply it and run nccl-tests inside the pod.
6. **Explain it.** Acceptance items 1 and 4 out loud.

## Cloud Foundation tie-back

Same thinking as network design in a landing zone: placement groups and AZ choice for latency, Transit Gateway bandwidth limits, and "one bad hop drags everything" when a shared inspection VPC becomes the bottleneck.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- See `concepts.md` (DRANET, AKS, AWS and Red Hat material from sweep snippets, not opened).
- Multus deployment URL, Multus tag and CNI plugin version: not checked.
