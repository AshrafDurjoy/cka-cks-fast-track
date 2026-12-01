# NCCL and multi-node training: concepts (M29)

Status: not run. Facts are from memory and marked not checked; confirm against the NCCL and PyTorch docs before quoting them in an interview.

| Concept | What it means | Why infra people care |
| --- | --- | --- |
| Data parallel (DDP) | Every GPU holds the whole model; each trains on different data; gradients are averaged every step | The averaging is network traffic every step |
| All-reduce | Every rank ends with the sum of everyone's tensor | The main collective in DDP; its speed sets step time |
| Ring all-reduce | Data moves around a ring of ranks in chunks; bandwidth-efficient | Latency grows with the number of ranks |
| Tree all-reduce | Reduce up a tree, broadcast down; lower latency at large scale | NCCL picks ring or tree by size (not checked) |
| NCCL | NVIDIA's collective library; uses NVLink inside a node and the network (InfiniBand or EFA via a plugin) between nodes | Most training hangs show up as NCCL timeouts |
| gloo | CPU collective backend in PyTorch | What `ddp_train.py` uses on the M1 |
| Tensor and pipeline parallel | Split one model across GPUs by layer slices or by stages | Needs fast links inside a node (NVLink) |
| FSDP and ZeRO | Shard parameters, gradients and optimizer state across ranks | Saves memory, adds communication |
| Rendezvous | How ranks find each other (`MASTER_ADDR`, `MASTER_PORT`, torchrun) | Headless Service DNS in `job.yaml` |
| Straggler | One slow rank slows every all-reduce | `--slow-rank` in `ddp_train.py`, design 13 |

## Debugging checklist

1. `NCCL_DEBUG=INFO` to see which transport and interfaces NCCL chose (env var name not checked).
2. Wrong interface: set `NCCL_SOCKET_IFNAME` to the pod network interface.
3. Hang at start: rendezvous address, port, firewall or NetworkPolicy, world size mismatch.
4. Hang mid-run: one rank died or is stuck; check every rank's last step, not only rank 0.
5. Slow steps: measure all-reduce time alone with `nccl-tests` (`all_reduce_perf`) before blaming the model.
6. On EKS: EFA device plugin, security group allowing all traffic between nodes in the group, nodes in one placement group (all not checked).

## Interview phrasing

"Step time is compute plus communication. I measure all-reduce bandwidth with nccl-tests, compare it to the link speed, and check topology: NVLink inside a node, EFA or InfiniBand across nodes. A gap usually means the wrong interface, missing EFA, or one bad node."

## Sources

- NVIDIA NCCL user guide (environment variables), `NVIDIA/nccl-tests` README, PyTorch distributed and FSDP docs, AWS EFA docs: not opened this cycle, not checked.
