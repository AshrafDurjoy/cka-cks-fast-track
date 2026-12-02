"""LLM serving sizing calculator for interviews and capacity plans (design/21). Status: unit tested.
Rules of thumb, not vendor numbers: decode is memory-bandwidth bound (each new token reads all weights
once), the KV cache grows with layers x KV heads x head size x context, and ~90% of GPU memory is usable.

  python3 -m tools.python.sizing --decode-tps 40 --concurrent 32 --context 4096
"""

import argparse
import math
from dataclasses import dataclass

BYTES = {"fp16": 2, "bf16": 2, "fp8": 1, "int4": 0.5}
USABLE = 0.9          # fraction of GPU memory for weights plus KV cache
BW_EFFICIENCY = 0.6   # fraction of peak memory bandwidth decode actually gets
TP_SIZES = (1, 2, 4, 8)


@dataclass(frozen=True)
class Model:
    params_b: float
    layers: int
    kv_heads: int
    head_dim: int


@dataclass(frozen=True)
class GPU:
    memory_gb: float
    bandwidth_tbs: float


def weights_gb(m, dtype):
    return m.params_b * BYTES[dtype]


def kv_bytes_per_token(m, dtype):
    return int(2 * m.layers * m.kv_heads * m.head_dim * BYTES[dtype])


def kv_gb_per_request(m, context, dtype):
    return kv_bytes_per_token(m, dtype) * context / 1e9


def max_concurrent(m, g, gpus, context, weight_dtype, kv_dtype):
    free = gpus * g.memory_gb * USABLE - weights_gb(m, weight_dtype)
    if free <= 0:
        return 0
    return math.floor(free / kv_gb_per_request(m, context, kv_dtype))


def decode_tokens_per_s(m, g, gpus, weight_dtype):
    seconds_per_token = weights_gb(m, weight_dtype) * 1e9 / (gpus * g.bandwidth_tbs * 1e12 * BW_EFFICIENCY)
    return 1 / seconds_per_token


def plan(m, g, decode_tps, concurrent, context, weight_dtypes=("fp8", "fp16"), kv_dtype="fp16"):
    """Smallest tensor-parallel group (then cheapest dtype) meeting single-stream decode speed and concurrency."""
    for gpus in TP_SIZES:
        for wd in weight_dtypes:
            c = max_concurrent(m, g, gpus, context, wd, kv_dtype)
            tps = decode_tokens_per_s(m, g, gpus, wd)
            if c >= concurrent and tps >= decode_tps:
                return {"gpus": gpus, "weights": wd, "concurrent": c, "decode_tps": round(tps, 1),
                        "weights_gb": weights_gb(m, wd), "kv_gb_per_request": round(kv_gb_per_request(m, context, kv_dtype), 3)}
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--decode-tps", type=float, default=40)
    ap.add_argument("--concurrent", type=int, default=32)
    ap.add_argument("--context", type=int, default=4096)
    a = ap.parse_args()
    print(plan(Model(70, 80, 8, 128), GPU(80, 3.35), a.decode_tps, a.concurrent, a.context))
