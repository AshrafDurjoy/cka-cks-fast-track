# Acceptance and test map: B55 GPU networking

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1; RDMA itself needs paid GPU nodes.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | All-reduce model (7), placement and NIC checker (4), manifests (3) | `python3 -m unittest tools.python.tests.test_allreduce`, `gpu/networking/tests/test_topology.py`, `test_manifests.py` | Build laptop | Pass |
| Integration | Both CLIs on good and bad inputs, all suites | `gpu/networking/tests/integration.sh` | Build laptop | Pass |
| Functional | Two rank pods reach each other over net1 | `gpu/networking/multus/verify.sh` | M1 (kind) | Not run |
| End to end | Install Multus and plugins, create the fabric, verify, clean up | `gpu/networking/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 100,000 all-reduce models under 1 s | `test_allreduce.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | 64 ranks, 2 GB of gradients, one link at 5 of 50 GB/s | you run the model | you explain why the collective is 10 times slower and the step about 2.2 times | `python3 -m tools.python.allreduce` |
| 2 | a job placed across two racks or on a node with a 100 Gb/s NIC | you run the checker | it names the rack split and the slow node | `topology_check.py ... --same-rack` |
| 3 | kind with Multus | you apply the lab | pods have net1 and ping over it | `tests/e2e.sh` |
| 4 | an interviewer asks "NCCL is slow on the new nodes" | you answer in 5 minutes | NCCL_DEBUG for the transport, nccl-tests busbw vs link speed, NIC counters, PCIe and NIC pairing, drain and ticket | `concepts.md`, spoken |
