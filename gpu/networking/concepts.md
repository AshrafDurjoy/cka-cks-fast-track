# GPU networking concepts

Status: not run. Facts below are from memory and sweep snippets (cycles 12 and 33), not checked; say "roughly" in interviews.

## The layers, fastest first

| Path | What | Rough speed (not checked) | Where you meet it |
| --- | --- | --- | --- |
| NVLink / NVSwitch | GPU to GPU inside one node (or one rack on rack-scale systems) | hundreds of GB/s per GPU | tensor parallel stays inside here |
| PCIe | GPU and NIC to the CPU | tens of GB/s | why GPU and NIC must share a PCIe root |
| InfiniBand | Lossless fabric between nodes, its own switches and subnet manager | 400 Gb/s per port class | most large training clusters |
| RoCEv2 | RDMA over Ethernet; needs lossless tuning (PFC, ECN) | same port speeds as Ethernet | clouds and neoclouds that want Ethernet |
| EFA (AWS) | AWS's RDMA-like transport (SRD) | per instance type | p5 and Trainium clusters |
| TCP | Plain sockets | far lower for all-reduce | what you get when RDMA silently fails |

## Words to use correctly

- **RDMA**: one machine writes into another's memory without the remote CPU. **GPUDirect RDMA**: the NIC reads and writes GPU memory directly, skipping host memory.
- **SR-IOV**: one physical NIC shows up as many virtual functions; each pod gets one. **Multus**: lets a pod have a second interface (the lab in `multus/`).
- **DRANET**: a DRA driver that publishes RDMA NICs as devices; a claim can ask for a GPU and a NIC on the same PCIe root (`claim-gpu-nic.yaml`).
- **NCCL**: the library that runs all-reduce over the best path it finds. `NCCL_DEBUG=INFO` shows which transport it chose; seeing `NET/Socket` instead of `NET/IB` means RDMA is not in use.
- **nccl-tests**: `all_reduce_perf -b 8 -e 8G -f 2 -g 8` prints algbw and busbw; busbw is comparable to link speed (`tools/python/allreduce.py` shows the formula).

## The interview answer: one slow link

Ring all-reduce moves data in 2(n-1) steps, and every step waits for the slowest link. One link at a tenth of speed makes the collective about 10 times slower for everyone (`python3 -m tools.python.allreduce`). Find it with per-rank timings, nccl-tests between node pairs, NIC counters and link speed; drain the node, resume from checkpoint, open a hardware ticket. Prevent it with burn-in tests and placement checks (`topology_check.py`).

## Sources

- DRANET docs (dranet.sigs.k8s.io guides for EKS EFA, GKE, AKS), AKS engineering blog, AWS containers blog, Red Hat developer article (October 2026): snippets in sweep cycle 33, not opened.
- Speeds, NCCL flags and nccl-tests arguments: from memory, not checked.
