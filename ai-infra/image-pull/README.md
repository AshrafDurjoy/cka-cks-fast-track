# Image pull model (B87)

Status: unit and integration tested on made-up manifests; never compared with a real pull. Free on the M1. Facts marked "not checked" come from search snippets (pages not opened).

A new GPU node cannot serve until it has pulled the serving image and loaded the model. The image pull is the part that varies most (`ai-infra/predictive-scaling` treats 10 to 20 GB images as normal). This lesson gives you a small model to reason about it: how long an eager pull takes, what lazy pulling really saves, and what an upgrade has to pull again.

## Files

| File | What it does |
| --- | --- |
| `image_pull.py` | Reads an OCI or Docker v2 image manifest and estimates the pull time with a download stage (several streams, a cap per stream, a shared pipe) and an in-order unpack stage. Compares eager, lazy and already cached. Costs an upgrade from the layers the node already has. |
| `fake/` | An ML-style image in 6 layers (base, Python, PyTorch, CUDA libraries, app, 14 GB of weights) and two upgrades. |
| `tests/`, `acceptance.md` | The six test levels. |

## Use (not run)

```bash
crane manifest --platform linux/arm64 <image> > manifest.json    # or: docker manifest inspect, one platform only
python3 ai-infra/image-pull/image_pull.py manifest.json --read-fraction 0.1 --profile slow
python3 ai-infra/image-pull/image_pull.py v2.json --upgrade-from v1.json
```

Rates are megabytes per second. The `slow` profile (a 1 Gbit pipe, 60 MB/s per stream, 40 MB/s unpacking) and the `fast` profile (10 Gbit, 400 MB/s unpacking) reproduce the order of magnitude and the ratio of one published comparison: about 280 s against 31 s for a 9.4 GB image here, against 266.7 s and 29.8 s in the snippet (about 9x).

## What the numbers teach

| Observation | Why |
| --- | --- |
| Faster disks and unpacking matter as much as a faster network | layers unpack in order, so a slow unpack stage is the bottleneck even with plenty of bandwidth |
| More download streams do not help a pull that is unpack bound | in the model, 3 streams are no faster than 1 at 40 MB/s unpacking; they only help when unpacking is fast |
| One huge layer cannot use the whole pipe | one stream is capped; split large content across layers |
| Lazy pulling shortens the start only if the start reads little | ML inference often reads nearly the whole image (snippet), so most of the cost comes back |
| Lazy pulling moves cost to run time | a slow or unreachable registry can stall a file read in a running container |
| Weights baked in a layer are pulled again when that layer is rebuilt | keep weights in a separate image or a volume so a code change moves 60 MB, not 14 GB |

## Calibrate it before you trust it

`tests/functional.sh` times a real `docker pull` on your machine and prints it next to the model's number. If they differ by more than 3x, change `BANDWIDTH_MBPS`, `STREAM_MBPS` and `UNPACK_MBPS` until they agree. Not run yet.

## Limits

- It ignores compression ratio, registry rate limits, memory pressure while unpacking and the time to start the container after the pull.
- containerd's default of 3 concurrent downloads and strict in-order unpacking are from memory, not checked.
- Pre-pulling (a DaemonSet that pulls the image on new nodes) and baking the image into the node image remove the pull from the critical path. They are not modelled here beyond the "already cached" line.
