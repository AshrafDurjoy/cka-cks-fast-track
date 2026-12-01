"""Read commits and deploy events from a git repo: commits from `git log --format=%H %ct` (oldest first),
deploys from tags named deploy-* (the tagged commit is the newest one shipped). Status: tested on a temp repo.

  python3 platform/metrics/from_git.py /path/to/repo > events.json
"""

import json
import subprocess
import sys


def _git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout


def commits(repo):
    out = []
    for line in _git(repo, "log", "--reverse", "--format=%H %ct").splitlines():
        sha, ts = line.split()
        out.append({"sha": sha, "time": int(ts)})
    return out


def deploys(repo, prefix="deploy-"):
    out = []
    for line in _git(repo, "for-each-ref", f"refs/tags/{prefix}*",
                     "--format=%(objectname) %(*objectname) %(creatordate:unix) %(refname:short)").splitlines():
        parts = line.split()
        if len(parts) == 4:  # annotated tag: object, peeled commit, date, name
            _, sha, ts, name = parts
        else:  # lightweight tag: commit, date, name
            sha, ts, name = parts
        out.append({"sha": sha, "time": int(ts), "service": name[len(prefix):].rsplit("-", 1)[0] or "default"})
    return sorted(out, key=lambda d: d["time"])


if __name__ == "__main__":
    repo = sys.argv[1] if len(sys.argv) > 1 else "."
    print(json.dumps({"commits": commits(repo), "deploys": deploys(repo)}))
