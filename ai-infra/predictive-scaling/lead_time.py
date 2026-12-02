"""How long a new GPU replica takes to serve its first request. Status: unit tested.
Stages from sweep cycle 57 snippets (not checked): provisioning about 90 s, node bootstrap about 45 s,
image pull the most variable (10 to 20 GB serving images), weights often over 100 GB, full cold starts
of 5 to 8 minutes and worse; warm nodes and cached images remove the first stages.
"""

import math


def stages(provision_s, bootstrap_s, image_gb, pull_gbps, weights_gb, load_gbps, warmup_s,
           warm_node=False, image_cached=False):
    return {
        "provision": 0 if warm_node else provision_s,
        "bootstrap": 0 if warm_node else bootstrap_s,
        "image_pull": 0 if image_cached else image_gb / pull_gbps,
        "weights": weights_gb / load_gbps,
        "warmup": warmup_s,
    }


def total(st):
    return sum(st.values())


def lead_hours(seconds):
    return max(1, math.ceil(seconds / 3600))
