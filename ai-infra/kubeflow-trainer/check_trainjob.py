"""Check a TrainJob against a namespace quota before submitting it: does the whole job fit, can it deadlock
without gang admission, and are resources set. Status: unit tested.

Deadlock rule (from the Kubeflow Trainer v2.4 blog, sweep 63): if the workers alone fit the quota but
workers plus the initializer do not, piecemeal admission lets workers take the quota and wait forever
for data the initializer cannot fetch. Gang admission (Kueue, workload-aware scheduling) admits all or
nothing, so the job waits instead of deadlocking.

  python3 ai-infra/kubeflow-trainer/check_trainjob.py ai-infra/kubeflow-trainer/trainjob.yaml ai-infra/kubeflow-trainer/quota.yaml
"""

import sys

INIT_DEFAULT = {"cpu": 1.0, "memory": 2 * 2**30}  # assumed initializer request, not checked


def cpu(v):
    v = str(v)
    return float(v[:-1]) / 1000 if v.endswith("m") else float(v)


def mem(v):
    v = str(v)
    for suf, mult in (("Gi", 2**30), ("Mi", 2**20), ("Ki", 2**10), ("G", 10**9), ("M", 10**6)):
        if v.endswith(suf):
            return float(v[: -len(suf)]) * mult
    return float(v)


def check(trainjob, quota, init=INIT_DEFAULT):
    spec = trainjob.get("spec", {})
    tr = spec.get("trainer", {})
    n = int(tr.get("numNodes", 1))
    req = tr.get("resourcesPerNode", {}).get("requests", {})
    lim = tr.get("resourcesPerNode", {}).get("limits", {})
    out = []
    if "cpu" not in req or "memory" not in req:
        out.append("set resourcesPerNode.requests cpu and memory")
    if "memory" not in lim:
        out.append("set resourcesPerNode.limits memory")
    hard = quota.get("spec", {}).get("hard", {})
    qcpu, qmem = cpu(hard.get("requests.cpu", "1e9")), mem(hard.get("requests.memory", "1e18"))
    wcpu, wmem = n * cpu(req.get("cpu", 0)), n * mem(req.get("memory", 0))
    has_init = bool(spec.get("initializer"))
    gang = "kueue.x-k8s.io/queue-name" in trainjob.get("metadata", {}).get("labels", {})
    if wcpu > qcpu or wmem > qmem:
        out.append(f"workers alone need {wcpu:g} CPU and {wmem / 2**30:g}Gi; quota is {qcpu:g} CPU and {qmem / 2**30:g}Gi")
    elif has_init and (wcpu + init["cpu"] > qcpu or wmem + init["memory"] > qmem):
        if gang:
            out.append("note: workers fit but workers plus initializer do not; gang admission will hold the job "
                       "(raise the quota or shrink the job)")
        else:
            out.append("deadlock risk: workers fit but not with the initializer; without gang admission workers "
                       "take the quota and wait for data forever")
    return out


def errors(findings):
    return [f for f in findings if not f.startswith("note:")]


if __name__ == "__main__":
    import yaml

    with open(sys.argv[1]) as f:
        tj = yaml.safe_load(f)
    with open(sys.argv[2]) as f:
        q = [d for d in yaml.safe_load_all(f) if d and d.get("kind") == "ResourceQuota"][0]
    found = check(tj, q)
    print("\n".join(found) or "OK: fits with room for the initializer")
    sys.exit(1 if errors(found) else 0)
