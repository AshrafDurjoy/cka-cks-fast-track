"""Manifest-last checkpoints: shards first, manifest last, so a crash mid-write never
looks like a valid checkpoint (design/05-checkpoint-storage.md). Stdlib only. Status: not run.
"""

import hashlib
import json
import os
import shutil


def _step_dir(root, step):
    return os.path.join(root, f"step-{step:08d}")


def shard_path(root, step, name):
    return os.path.join(_step_dir(root, step), f"{name}.bin")


def _manifest_path(root, step):
    return os.path.join(_step_dir(root, step), "MANIFEST.json")


def write_shard(root, step, name, data):
    os.makedirs(_step_dir(root, step), exist_ok=True)
    tmp = shard_path(root, step, name) + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, shard_path(root, step, name))
    return hashlib.sha256(data).hexdigest()


def write_manifest(root, step, sums):
    tmp = _manifest_path(root, step) + ".tmp"
    with open(tmp, "w") as f:
        json.dump({"step": step, "shards": sums}, f)
    os.replace(tmp, _manifest_path(root, step))


def write(root, step, shards):
    """Write every shard, then the manifest. In DDP each rank writes its shard and rank 0 the manifest."""
    sums = {name: write_shard(root, step, name, data) for name, data in shards.items()}
    write_manifest(root, step, sums)


def steps(root):
    if not os.path.isdir(root):
        return []
    out = []
    for d in os.listdir(root):
        if d.startswith("step-"):
            out.append(int(d[5:]))
    return sorted(out)


def _complete(root, step):
    try:
        with open(_manifest_path(root, step)) as f:
            sums = json.load(f)["shards"]
        for name, digest in sums.items():
            with open(shard_path(root, step, name), "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() != digest:
                    return False
        return True
    except (OSError, ValueError, KeyError):
        return False


def latest_complete(root):
    for step in reversed(steps(root)):
        if _complete(root, step):
            return step
    return None


def latest_complete_at(root, step):
    """step if that step is complete, else None."""
    return step if _complete(root, step) else None


def read(root, step):
    with open(_manifest_path(root, step)) as f:
        names = json.load(f)["shards"]
    out = {}
    for name in names:
        with open(shard_path(root, step, name), "rb") as f:
            out[name] = f.read()
    return out


def prune(root, keep):
    for step in steps(root)[:-keep]:
        shutil.rmtree(_step_dir(root, step), ignore_errors=True)
