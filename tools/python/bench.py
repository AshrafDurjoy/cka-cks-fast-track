"""Serving benchmark for any OpenAI-compatible endpoint (llama.cpp server, vLLM).

Usage (Status: not run):
  python3 -m tools.python.bench --url http://127.0.0.1:8080/v1/chat/completions \
      --model local --prompts prompts.txt --runs 20 --gpu-hourly-price 0

Measures per request: time to first token (TTFT), total latency, decode tokens per second.
Token count is the number of streamed content chunks, which is close to, but not exactly,
the token count. Write that caveat next to any number you publish. Plan day 22, GPU day 23.
"""

import argparse
import json
import sys
import time
import urllib.request


def percentile(values, p):
    """Linear-interpolated percentile, same method as numpy's default."""
    if not values:
        raise ValueError("no values")
    s = sorted(values)
    k = (len(s) - 1) * p / 100.0
    lo = int(k)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def parse_sse_line(line):
    """Return streamed text, '' for lines with no text, None at the end marker."""
    line = line.strip()
    if not line.startswith("data:"):
        return ""
    body = line[5:].strip()
    if body == "[DONE]":
        return None
    try:
        delta = json.loads(body)["choices"][0].get("delta", {})
    except (ValueError, KeyError, IndexError):
        return ""
    return delta.get("content") or ""


def summarise(runs):
    ttft = [r["first_token"] - r["start"] for r in runs]
    lat = [r["end"] - r["start"] for r in runs]
    tps = [r["tokens"] / (r["end"] - r["first_token"]) for r in runs if r["end"] > r["first_token"]]
    return {
        "requests": len(runs),
        "ttft_p50": percentile(ttft, 50),
        "ttft_p95": percentile(ttft, 95),
        "latency_p50": percentile(lat, 50),
        "latency_p95": percentile(lat, 95),
        "tokens_per_second_p50": percentile(tps, 50) if tps else 0.0,
    }


def cost_per_million_tokens(hourly_price, tokens_per_second):
    if tokens_per_second <= 0:
        raise ValueError("throughput must be above zero")
    return hourly_price / (tokens_per_second * 3600) * 1_000_000


def kv_cache_bytes_per_token(layers, kv_heads, head_dim, dtype_bytes):
    """KV cache per token: keys and values, per layer, per KV head. Check the model config."""
    return 2 * layers * kv_heads * head_dim * dtype_bytes


def weights_gib(params, dtype_bytes):
    return params * dtype_bytes / 2**30


def one_request(url, model, prompt, max_tokens, timeout):
    body = json.dumps({"model": model, "stream": True, "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    first = None
    tokens = 0
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        for raw in resp:
            text = parse_sse_line(raw.decode("utf-8", "ignore"))
            if text is None:
                break
            if text:
                tokens += 1
                if first is None:
                    first = time.perf_counter()
    end = time.perf_counter()
    return {"start": start, "first_token": first or end, "end": end, "tokens": tokens}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Benchmark an OpenAI-compatible endpoint")
    ap.add_argument("--url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--prompts", required=True, help="file, one prompt per line")
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--max-tokens", type=int, default=128)
    ap.add_argument("--timeout", type=float, default=120)
    ap.add_argument("--gpu-hourly-price", type=float, default=0.0)
    args = ap.parse_args(argv)
    with open(args.prompts) as f:
        prompts = [p.strip() for p in f if p.strip()]
    runs = [one_request(args.url, args.model, prompts[i % len(prompts)], args.max_tokens, args.timeout)
            for i in range(args.runs)]
    s = summarise(runs)
    if args.gpu_hourly_price > 0 and s["tokens_per_second_p50"] > 0:
        s["cost_per_million_tokens_single_stream"] = cost_per_million_tokens(
            args.gpu_hourly_price, s["tokens_per_second_p50"])
    print(json.dumps(s, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
