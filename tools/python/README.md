# tools/python: infrastructure tools for the 30-day plan

Status: not run. Standard library only, so nothing to install. Tests use `unittest`.

```bash
python3 -m unittest discover -s tools/python/tests -t .     # not run
```

| Tool | Plan day | What it teaches |
| --- | --- | --- |
| `podhealth.py pods` | 4, 6 | Read `kubectl -o json`, find not-ready, waiting and restarting pods |
| `podhealth.py gpus` | 6 | GPU requests against allocatable `nvidia.com/gpu` per node |
| `retry.py` | 10 | Exponential backoff with an injectable sleep, so it is testable |
| `promq.py` | 5 | Prometheus HTTP API: instant queries and firing alerts |
| `tagaudit.py` | 17 | Required-tag audit from the AWS tagging API, CI-friendly exit code |
| `alertsink.py` | 19 | Alertmanager webhook receiver, localhost only |
| `bench.py` | 22, 23 | TTFT, p50 and p95 latency, decode tokens per second, cost per million tokens, KV cache and weight sizing |

How to learn each one, in the repo's method:
1. Read the test file first. It is the spec.
2. Run the tests. Read the module line by line.
3. Break one function on purpose and watch which test fails.
4. Delete the module and rebuild it from the tests alone, timed.

Notes:
- `bench.py` counts streamed chunks as tokens. That is close to, not exactly, the real token count. Say so next to any number you publish.
- `bench.py` cost is single-stream. Batched serving gives much lower cost per token. Measure with concurrency before you compare GPUs.
- `kv_cache_bytes_per_token` uses 2 x layers x KV heads x head size x bytes. Take the numbers from the model's `config.json`.

## Sources

- Python standard library docs, Prometheus HTTP API docs, Alertmanager webhook payload docs, AWS Resource Groups Tagging API reference: not opened this cycle, not checked.
