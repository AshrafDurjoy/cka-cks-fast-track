#!/usr/bin/env python3
"""A small model of container image pull time, and of what an upgrade has to pull. Status: unit tested on made-up manifests and rates; never
compared with a real pull. The rates are in megabytes per second (1 MB = 1,000,000 bytes).

Model: layers download in manifest order on `concurrency` streams, each stream capped at `stream_mbps` and all streams sharing
`bandwidth_mbps`; each layer pays one `rtt_s`; layers unpack strictly in order, each after its own download and the previous unpack. Lazy
pulling starts the container after reading only `read_fraction` of the bytes (plus decompression) and defers the rest to run time.

Anchors from search snippets (pages not opened, figures not checked): a 9.4 GB PyTorch image took 266.7 s on a gp3 volume and 29.8 s with faster
compute, NVMe storage, zstd and parallel unpacking (about 9x); lazy pulling made cold time to first prediction independent of image size in one
paper (16.9 to 17.6 s against 24.5 to 573.0 s eager); one article warns that ML inference often reads nearly the whole image before serving.
This model gives about 280 s and 31 s for a 9.4 GB image in 5 layers with the slow and fast profiles in the tests, the same order of
magnitude and ratio. Concurrency 3 is from memory of the containerd default, not checked.

Input: an OCI or Docker v2 image manifest (for example from `crane manifest <image>` or `docker manifest inspect`), one platform, not an index.

Use:  python3 image_pull.py manifest.json [--cached sha256:... ...] [--read-fraction 0.1] [--profile slow|fast]      (not run)
"""

import argparse
import json
import sys

PROFILES = {
    "slow": dict(bandwidth_mbps=125, stream_mbps=60, concurrency=3, unpack_mbps=40, rtt_s=0.05),
    "fast": dict(bandwidth_mbps=1250, stream_mbps=400, concurrency=6, unpack_mbps=400, rtt_s=0.02),
}
GB = 1000 ** 3


def parse_manifest(text):
    try:
        d = json.loads(text)
    except ValueError:
        raise ValueError("not JSON: expected an image manifest")
    if not isinstance(d, dict):
        raise ValueError("expected a JSON object")
    if "manifests" in d:
        raise ValueError("this is an image index: pick one platform's manifest (for example the linux/arm64 entry) and pass that")
    ls = d.get("layers")
    if not isinstance(ls, list) or not ls:
        raise ValueError("no layers in the manifest")
    out = []
    for l in ls:
        if not isinstance(l, dict) or "digest" not in l or not isinstance(l.get("size"), int) or l["size"] < 0:
            raise ValueError("every layer needs a digest and a non-negative integer size")
        out.append({"digest": l["digest"], "size": l["size"]})
    return out


def pull_plan(layers, cached):
    todo = [l for l in layers if l["digest"] not in cached]
    return {"layers": todo, "bytes": sum(l["size"] for l in todo)}


def _check(bandwidth_mbps, stream_mbps, concurrency, unpack_mbps, rtt_s):
    if min(bandwidth_mbps, stream_mbps, unpack_mbps) <= 0 or concurrency < 1 or rtt_s < 0:
        raise ValueError("rates must be positive, concurrency at least 1, rtt not negative")


def eager_seconds(layers, bandwidth_mbps, stream_mbps, concurrency, unpack_mbps, rtt_s):
    _check(bandwidth_mbps, stream_mbps, concurrency, unpack_mbps, rtt_s)
    if not layers:
        return 0.0
    pending = list(range(len(layers)))[::-1]
    active = {}                      # index -> remaining bytes
    done = {}
    t = 0.0
    while pending or active:
        while pending and len(active) < concurrency:
            i = pending.pop()
            active[i] = float(layers[i]["size"])
        rate = min(stream_mbps, bandwidth_mbps / len(active)) * 1e6
        step = min(r / rate for r in active.values())
        t += step
        for i in list(active):
            active[i] -= step * rate
            if active[i] <= 1e-6:
                del active[i]
                done[i] = t + rtt_s
    u = 0.0
    for i, l in enumerate(layers):
        u = max(u, done[i]) + l["size"] / (unpack_mbps * 1e6)
    return u


def lazy_start_seconds(layers, read_fraction, bandwidth_mbps, stream_mbps, concurrency, unpack_mbps, rtt_s):
    _check(bandwidth_mbps, stream_mbps, concurrency, unpack_mbps, rtt_s)
    if not 0 <= read_fraction <= 1:
        raise ValueError("read_fraction must be between 0 and 1")
    read = sum(l["size"] for l in layers) * read_fraction
    pipe = min(bandwidth_mbps, stream_mbps * concurrency) * 1e6
    return read / pipe + read / (unpack_mbps * 1e6) + rtt_s * len(layers)


def compare(layers, cached, read_fraction, **p):
    plan = pull_plan(layers, cached)
    eager = eager_seconds(plan["layers"], **p)
    lazy = lazy_start_seconds(plan["layers"], read_fraction, **p) if plan["layers"] else 0.0
    warnings = ["lazy pulling moves part of the download to run time: if the registry is slow or unreachable later, the running container "
                "can stall or fail on a file read"]
    if read_fraction >= 0.7:
        warnings.append("this workload reads most of the image at start, so lazy pulling gives little back (ML inference often does)")
    return {"bytes_to_pull": plan["bytes"], "eager_s": eager, "lazy_start_s": lazy, "cached_s": 0,
            "lazy_deferred_bytes": plan["bytes"] - int(plan["bytes"] * read_fraction), "warnings": warnings}


def upgrade_cost(old, new):
    have = {l["digest"] for l in old}
    changed = [l for l in new if l["digest"] not in have]
    total = sum(l["size"] for l in new)
    b = sum(l["size"] for l in changed)
    advice = []
    if changed and max(l["size"] for l in changed) >= 10 * GB or (total and b / total >= 0.5 and b >= GB):
        advice.append("a large layer was rebuilt and has to be pulled again: keep big stable data such as model weights in a separate image "
                      "or a volume so a code change does not move it")
    return {"bytes": b, "changed_layers": len(changed), "advice": advice}


def _t(s):
    return f"{s:.0f} s" if s < 600 else f"{s / 60:.1f} min"


def report(layers, cached, read_fraction, **p):
    c = compare(layers, cached, read_fraction, **p)
    out = [f"{len(layers)} layers, {sum(l['size'] for l in layers) / GB:.2f} GB; {c['bytes_to_pull'] / GB:.2f} GB to pull after the cache.",
           f"eager pull (all layers, then start): {_t(c['eager_s'])}",
           f"lazy start (reading {read_fraction * 100:.0f}% at start): {_t(c['lazy_start_s'])}, {c['lazy_deferred_bytes'] / GB:.2f} GB still to fetch while running",
           "already cached on the node: 0 s"]
    out += ["Warning: " + w for w in c["warnings"]]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("manifest")
    ap.add_argument("--cached", nargs="*", default=[])
    ap.add_argument("--read-fraction", type=float, default=0.1)
    ap.add_argument("--profile", choices=sorted(PROFILES), default="slow")
    ap.add_argument("--upgrade-from", help="manifest of the version already on the node")
    a = ap.parse_args()
    try:
        layers = parse_manifest(open(a.manifest).read())
        sys.stdout.write(report(layers, set(a.cached), a.read_fraction, **PROFILES[a.profile]))
        if a.upgrade_from:
            u = upgrade_cost(parse_manifest(open(a.upgrade_from).read()), layers)
            print(f"upgrade from {a.upgrade_from}: {u['changed_layers']} layer(s), {u['bytes'] / GB:.2f} GB to pull")
            for adv in u["advice"]:
                print("Advice: " + adv)
    except (ValueError, OSError) as e:
        sys.exit(f"image_pull: {e}")
