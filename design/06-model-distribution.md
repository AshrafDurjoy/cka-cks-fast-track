# Design 06: distribute a 300 GB model to 1,000 GPU workers

Status: not run. 40-minute spoken design. The prompt shape is from an interview guide quoted in `docs/research/hiring-bar.md` (snippet only); numbers are invented assumptions.

## Requirements

- A new model version (300 GB of weights) must reach 1,000 inference workers within 15 minutes.
- No single storage endpoint may be the bottleneck; workers keep serving the old version until the new one is loaded.
- Out of scope: how the model was trained.

## Numbers

| Item | Working |
| --- | --- |
| Total bytes | 1,000 x 300 GB = 300 TB if every worker pulls from the origin |
| Origin at 100 Gbit/s (assumed) | about 12.5 GB/s, so 300 TB takes 6.7 hours: too slow |
| Per-worker NIC (assumed 25 Gbit/s) | about 3 GB/s, so one copy takes about 100 s at full speed |
| Target | about 15 minutes, so a fan-out tree or peer-to-peer is required |

## Design

- Chunk the weights (for example 64 MB chunks with checksums) and publish a manifest.
- Peer-to-peer distribution (BitTorrent-style, or a tree): the origin seeds a few workers per rack; each worker serves chunks it already has to rack neighbours.
- Rack-aware: prefer peers in the same rack to keep traffic off the spine.
- Staged rollout: 1% canary loads and passes a health check, then the rest; the old version keeps serving until the new one is ready (blue-green per worker).
- Local NVMe cache so a restart does not re-download.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Corrupt chunk | Bad model loaded | Checksum per chunk, re-fetch from another peer |
| Slow peers | Long tail | Request each chunk from several peers, cancel the slower one |
| Origin overloaded | Everyone waits | Seed only a few, rate-limit the origin |
| Bad model version | Wrong answers everywhere | Canary with an evaluation gate, keep old weights for instant rollback |

## Trade-offs

Peer-to-peer speed versus complexity and security (peers must be authenticated); tree (predictable) versus swarm (resilient); disk cache cost versus re-download time.

## Spoken-review checklist

- [ ] Showed why a single origin fails, with numbers
- [ ] Explained chunking, checksums and the manifest
- [ ] Used rack awareness
- [ ] Covered rollback without downtime

## Sources

- `docs/research/hiring-bar.md` (read in B26). Dragonfly and Kraken (open-source P2P image distribution) docs: not opened this cycle, not checked.
