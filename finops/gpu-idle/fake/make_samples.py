"""Make a small fake Prometheus export for the idle lab and the tests: four pods over 3 hours at 5-minute
steps. Run once to regenerate fake/samples.json. Status: run on the build laptop.

  python3 finops/gpu-idle/fake/make_samples.py > finops/gpu-idle/fake/samples.json
"""

import json

PODS = [  # pod, kind, team, gpus, sm_active per sample index
    ("nb-alice", "notebook", "research", 1, lambda i: 0.0),
    ("train-llm", "training", "research", 8, lambda i: 0.7 if i < 12 else 0.0),
    ("serve-embed", "inference", "search", 1, lambda i: 0.02),
    ("nb-keep", "notebook", "search", 1, lambda i: 0.0),
]

samples = []
for pod, kind, team, gpus, sm in PODS:
    labels = {"exported_pod": pod, "exported_namespace": "ml", "pod": "dcgm-exporter-7x", "team": team,
              "kind": kind, "gpus": str(gpus)}
    if pod == "nb-keep":
        labels["keep"] = "true"
    for i in range(37):  # 0..180 minutes
        samples.append({"labels": labels, "ts": i * 300, "util": 40 if sm(i) else 0, "sm_active": sm(i)})
print(json.dumps(samples))
