"""Which LLM serving stack fits a workload, and why. Status: unit tested. Rules of thumb from this
course's labs and sweep snippets (not checked): SGLang tends to win when most requests share a prefix
(one 2026 comparison puts the line near 60%), vLLM for unique prompts, broad hardware and simpler ops;
split prefill and decode only when long prompts and a tight TTFT meet real scale (Dynamo and llm-d
advise starting aggregated); multi-node replicas need LeaderWorkerSet; scale to zero means a cold start.

  python3 -m tools.python.stack_choice --params-b 70 --gpus-per-replica 4 --replicas 8 --prefix-reuse 0.7
"""

import argparse
from dataclasses import dataclass

GPUS_PER_NODE = 8


@dataclass
class Workload:
    params_b: float
    gpus_per_replica: int
    replicas: int
    traffic: str  # "steady" or "bursty"
    prefix_reuse: float  # share of requests sharing a long prefix, 0..1
    prompt_tokens: int
    ttft_ms: int
    team_size: int
    hardware: str = "nvidia"
    scale_to_zero: bool = False
    prefer: str = ""


def choose(wl):
    reasons, extras = [], []
    engine = "vllm"
    if wl.prefix_reuse > 0.6 and wl.hardware == "nvidia":
        engine = "sglang"
        reasons.append(f"{wl.prefix_reuse:.0%} of requests share a prefix: RadixAttention reuses it")
    elif wl.hardware != "nvidia":
        reasons.append(f"{wl.hardware} hardware: vLLM has the widest support")
    else:
        reasons.append("mostly unique prompts: vLLM, the widest support and simplest operations")

    disagg = wl.prompt_tokens >= 4000 and wl.ttft_ms <= 500 and wl.replicas >= 8
    cache_routing = wl.prefix_reuse > 0.5 and wl.replicas >= 4

    if wl.gpus_per_replica > GPUS_PER_NODE:
        extras.append("lws")
        reasons.append(f"{wl.gpus_per_replica} GPUs per replica spans nodes: LeaderWorkerSet groups, restart as a unit")

    if disagg:
        extras.append("disaggregated prefill and decode")
        stack = "dynamo" if (wl.prefer == "dynamo" and wl.hardware == "nvidia") else "llm-d"
        reasons.append(f"{wl.prompt_tokens}-token prompts with a {wl.ttft_ms} ms TTFT at {wl.replicas} replicas: "
                       "separate prefill from decode")
    elif cache_routing:
        stack = "llm-d"
        reasons.append("many replicas and shared prefixes: route by KV cache affinity (see ai-infra/llm-d)")
    elif wl.traffic == "bursty" and wl.scale_to_zero:
        stack = "kserve-serverless"
        reasons.append("bursty and idle often: KServe Serverless scales to zero; accept the cold start "
                       "or keep one warm (tools/python/replicas.py)")
    else:
        stack = "deployment+gateway"
        reasons.append("a plain Deployment behind the gateway (ai-infra/llm-gateway) is enough")

    if wl.team_size <= 2 and stack in ("llm-d", "dynamo"):
        reasons.append(f"a {wl.team_size}-person team will struggle to run {stack}; start aggregated and add it when metrics demand it")
    return {"engine": engine, "stack": stack, "extras": extras, "reasons": reasons}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--params-b", type=float, default=8)
    ap.add_argument("--gpus-per-replica", type=int, default=1)
    ap.add_argument("--replicas", type=int, default=2)
    ap.add_argument("--traffic", default="steady", choices=["steady", "bursty"])
    ap.add_argument("--prefix-reuse", type=float, default=0.1)
    ap.add_argument("--prompt-tokens", type=int, default=1000)
    ap.add_argument("--ttft-ms", type=int, default=1000)
    ap.add_argument("--team-size", type=int, default=3)
    ap.add_argument("--hardware", default="nvidia")
    ap.add_argument("--scale-to-zero", action="store_true")
    ap.add_argument("--prefer", default="")
    a = ap.parse_args()
    r = choose(Workload(a.params_b, a.gpus_per_replica, a.replicas, a.traffic, a.prefix_reuse, a.prompt_tokens,
                        a.ttft_ms, a.team_size, a.hardware, a.scale_to_zero, a.prefer))
    print(f"engine {r['engine']}, stack {r['stack']}" + (f", plus {', '.join(r['extras'])}" if r["extras"] else ""))
    for x in r["reasons"]:
        print(" -", x)
