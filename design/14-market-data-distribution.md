# Design 14: low-latency market data distribution

Status: not run. 40-minute spoken design for Track T interviews. All numbers are invented assumptions for practice.

## Requirements

- Receive exchange feeds in a colocation data centre and deliver normalised ticks to 200 trading strategies on 50 servers.
- Median added latency under 10 microseconds inside the rack, no message loss without detection, replay for research.
- Out of scope: order entry and the strategies.

## Numbers

| Item | Working |
| --- | --- |
| Peak feed rate (assumed) | 5 million messages per second across feeds, bursts at market open |
| Message size | about 64 bytes, so about 320 MB/s, about 2.6 Gbit/s |
| Daily capture | 6.5 trading hours at an average of 1 million/s x 64 B, about 1.5 TB a day |
| Budget | 10 microseconds rules out the kernel network stack on every hop |

## Design

- Feed handlers on dedicated hosts, pinned to isolated CPU cores (`isolcpus`, IRQ affinity), NIC on the same NUMA node.
- Kernel bypass (DPDK or vendor libraries such as Onload, not checked) for receive; busy-polling, no sleeping threads.
- Distribution by UDP multicast inside the rack: one send reaches every subscriber; sequence numbers on every message.
- Gap detection: a subscriber that sees a sequence jump asks a retransmit server or re-requests a snapshot.
- Capture: a passive tap or a separate subscriber writes everything with hardware timestamps for replay.
- Monitoring off the hot path: latency histograms per hop, sampled, shipped by another core.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Microburst at open | Buffer overflow, drops | Large NIC ring buffers, fast consumers, alert on drops |
| Slow subscriber | Falls behind | Multicast means it cannot slow others; it must catch up from snapshot |
| Clock drift | Wrong latency numbers | PTP time sync, monitor offset |
| Feed handler crash | Gap for all | Hot standby handler on a second line (A and B feeds) |

## Trade-offs

Kernel bypass (speed, harder ops) versus normal sockets (simpler, tens of microseconds slower); multicast (efficient, no backpressure) versus TCP fan-out (reliable, slow); Kubernetes does not fit the hot path, but fits research and replay.

## Spoken-review checklist

- [ ] Latency budget per hop
- [ ] CPU pinning, NUMA and kernel bypass named with reasons
- [ ] Sequence numbers and gap recovery
- [ ] Where Kubernetes fits and where it does not

## Free on the M1

The Linux parts (CPU pinning, IRQs, `perf`) in `linux/deep/`; multicast is not practical in kind.

## Sources

- DPDK docs, Linux kernel docs on CPU isolation and PTP: not opened this cycle, not checked.
