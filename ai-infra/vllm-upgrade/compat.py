"""Can this serving engine run on this node? Reads compat.yaml and answers ok, ok with a condition, or
no with the fix. Status: unit tested against the teaching table (numbers not checked).

  python3 ai-infra/vllm-upgrade/compat.py vllm-0.33.0 --driver 550 --gpu hopper
"""

import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def ver(s):
    return tuple(int(x) for x in str(s).split("."))


def load(path=os.path.join(HERE, "compat.yaml")):
    try:
        import yaml
    except ImportError:  # the table also ships as JSON for machines without PyYAML
        with open(path.replace(".yaml", ".json")) as f:
            return json.load(f)
    with open(path) as f:
        return yaml.safe_load(f)


def check(engine, driver_major, gpu, table):
    if engine not in table["engines"]:
        return {"ok": False, "mode": "unknown", "reasons": [f"{engine} not in the table: add it before upgrading"]}
    cuda = table["engines"][engine]["cuda"]
    major = cuda.split(".")[0]
    need = table["gpu_min_cuda"].get(gpu)
    if need is None:
        return {"ok": False, "mode": "unknown", "reasons": [f"GPU generation {gpu} not in the table"]}
    if ver(cuda) < ver(need):
        return {"ok": False, "mode": "gpu", "reasons": [f"{gpu} needs CUDA {need}+, {engine} ships {cuda}"]}
    full = table["full_driver"][cuda]
    if driver_major >= full:
        return {"ok": True, "mode": "native", "reasons": [f"driver {driver_major} >= {full} for CUDA {cuda}"]}
    minor = table["minor_compat_driver"].get(major)
    if minor is not None and driver_major >= minor:
        return {"ok": True, "mode": "minor-version",
                "reasons": [f"runs via minor version compatibility (driver {driver_major} >= {minor}); "
                            "some features limited, test before rollout"]}
    if gpu in table["forward_compat_gpus"]:
        pkg = "cuda-compat-" + cuda.replace(".", "-")
        return {"ok": True, "mode": "forward",
                "reasons": [f"needs {pkg} in the image (forward compatibility) or a driver upgrade to {full}"]}
    return {"ok": False, "mode": "driver", "reasons": [f"upgrade the node driver to {full} or later"]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("engine")
    ap.add_argument("--driver", type=int, required=True)
    ap.add_argument("--gpu", required=True)
    a = ap.parse_args()
    r = check(a.engine, a.driver, a.gpu, load())
    print(("OK" if r["ok"] else "NO") + f" ({r['mode']}): " + "; ".join(r["reasons"]))
    raise SystemExit(0 if r["ok"] else 1)
