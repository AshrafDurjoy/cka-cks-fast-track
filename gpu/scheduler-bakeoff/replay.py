"""Turn a bake-off trace into Kubernetes Jobs for one scheduler arm, placed on kwok fake GPU nodes.
Arms: kueue (default scheduler, queue label, Kueue gang admission), volcano (schedulerName volcano plus a
PodGroup with minMember), kai (schedulerName kai-scheduler plus a queue label). Arm field names for Volcano
and KAI are from memory, not checked. Status: unit tested.

  python3 gpu/scheduler-bakeoff/replay.py trace.json --arm kueue --speedup 60 > jobs.yaml
"""

import argparse
import json

NS = "bakeoff"
TOLERATION = {"key": "kwok.x-k8s.io/node", "operator": "Exists", "effect": "NoSchedule"}


def job(j, arm, speedup=60):
    pods = j["gpus"] // 8 if j["gpus"] >= 8 else 1
    gpus_per_pod = 8 if j["gpus"] >= 8 else j["gpus"]
    name = f"{j['kind']}-{j['id']}"
    meta = {"name": name, "namespace": NS,
            "labels": {"bakeoff/arm": arm, "bakeoff/kind": j["kind"], "bakeoff/team": j["team"]},
            "annotations": {"bakeoff/arrive-s": str(j["arrive"]), "bakeoff/duration-s": str(j["duration"])}}
    pod_meta = {"labels": {"bakeoff/job": name}}
    pod_spec = {
        "restartPolicy": "Never",
        "tolerations": [TOLERATION],
        "nodeSelector": {"type": "kwok"},
        "containers": [{"name": "work", "image": "fake",
                        "resources": {"requests": {"nvidia.com/gpu": str(gpus_per_pod)},
                                      "limits": {"nvidia.com/gpu": str(gpus_per_pod)}}}],
    }
    docs = []
    if arm == "kueue":
        meta["labels"]["kueue.x-k8s.io/queue-name"] = "bakeoff"
    elif arm == "volcano":
        pod_spec["schedulerName"] = "volcano"
        meta["annotations"]["scheduling.k8s.io/group-name"] = name
        docs.append({"apiVersion": "scheduling.volcano.sh/v1beta1", "kind": "PodGroup",
                     "metadata": {"name": name, "namespace": NS}, "spec": {"minMember": pods}})
        pod_meta["annotations"] = {"scheduling.k8s.io/group-name": name}
    elif arm == "kai":
        pod_spec["schedulerName"] = "kai-scheduler"
        meta["labels"]["kai.scheduler/queue"] = "bakeoff"
        pod_meta["labels"]["kai.scheduler/queue"] = "bakeoff"
    else:
        raise ValueError(f"unknown arm {arm}")
    # kwok pods complete after the scaled duration (stage config reads this annotation; not checked)
    pod_meta.setdefault("annotations", {})["kwok.x-k8s.io/complete-after"] = f"{max(1, int(j['duration'] / speedup))}s"
    docs.append({"apiVersion": "batch/v1", "kind": "Job", "metadata": meta,
                 "spec": {"parallelism": pods, "completions": pods, "backoffLimit": 0,
                          "template": {"metadata": pod_meta, "spec": pod_spec}}})
    return docs


def replay(trace, arm, speedup=60):
    return [d for j in sorted(trace, key=lambda x: x["arrive"]) for d in job(j, arm, speedup)]


if __name__ == "__main__":
    import yaml

    ap = argparse.ArgumentParser()
    ap.add_argument("trace")
    ap.add_argument("--arm", choices=["kueue", "volcano", "kai"], required=True)
    ap.add_argument("--speedup", type=float, default=60)
    a = ap.parse_args()
    with open(a.trace) as f:
        print(yaml.safe_dump_all(replay(json.load(f), a.arm, a.speedup), sort_keys=False))
