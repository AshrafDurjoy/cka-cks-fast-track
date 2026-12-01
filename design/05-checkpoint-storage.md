# Design 05: checkpoint storage for large training runs

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- A 512-GPU run writes a checkpoint every 30 minutes and must resume within 10 minutes of a failure.
- Keep the last 5 checkpoints hot, older ones archived for 90 days.
- Out of scope: dataset storage and the training loop.

## Numbers

| Item | Working |
| --- | --- |
| Checkpoint size (assumed 70B model with optimiser state) | about 1 TB |
| Write window target | under 2 minutes, so about 8 GB/s aggregate |
| Per-node share | 64 nodes, so about 130 MB/s each: fine for local NVMe, hard for one NFS server |
| Hot capacity | 5 x 1 TB = 5 TB plus headroom |
| Archive per run | 48 checkpoints a day x 1 TB, so keep only selected ones |

## Design

- Two tiers: each node writes its shard to local NVMe first (fast, training continues), then an async uploader copies shards to object storage (S3).
- Manifest written last: a checkpoint counts only when every shard and the manifest are present (atomic commit).
- Resume: read the latest complete manifest; nodes pull their shards in parallel.
- Lifecycle rules move old checkpoints to cheaper storage and delete after 90 days.
- Optional parallel filesystem (FSx for Lustre) in front of S3 when restore speed matters more than cost.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Node dies mid-upload | Partial checkpoint | Manifest-last rule: incomplete ones are ignored |
| Object store throttling | Slow writes | Spread keys across prefixes, limit concurrency |
| Silent corruption | Bad resume | Checksums per shard in the manifest, verify on read |
| Disk full on node | Training crash | Keep 2 local slots, delete after upload confirmed |

## Trade-offs

Checkpoint often (less lost work) versus write cost and stall time; local-first (fast) versus direct to shared storage (simpler, slower); Lustre speed versus S3 cost.

## Spoken-review checklist

- [ ] Computed checkpoint size and bandwidth
- [ ] Described the atomic manifest
- [ ] Gave a resume time estimate
- [ ] Named the cost lever (lifecycle tiers)

## Free on the M1

Practise the manifest-last pattern in B31 with LocalStack S3 (`docs/m1-free-path.md`).

## Sources

- Amazon S3 docs (performance guidelines, lifecycle rules), FSx for Lustre docs: not opened this cycle, not checked.
