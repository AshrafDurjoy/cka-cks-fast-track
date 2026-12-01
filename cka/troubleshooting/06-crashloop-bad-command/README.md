# 06. CrashLoopBackOff from a failing start command

Lab: kind-cka
Status: not run

## Scenario

In `cka-ts-06`, Deployment `worker` restarts over and over. It should print `working` every 10 seconds forever. Find why the container exits and fix the Deployment. Keep the loop.

```bash
cka/troubleshooting/06-crashloop-bad-command/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-06 get pods                       # CrashLoopBackOff, RESTARTS climbing
kubectl -n cka-ts-06 describe pod -l app=worker | grep -A5 "Last State"   # Terminated, Exit Code: 1
kubectl -n cka-ts-06 logs deploy/worker --previous  # cat: can't open '/config/worker.conf'
kubectl -n cka-ts-06 patch deploy worker --type=json \
  -p '[{"op":"replace","path":"/spec/template/spec/containers/0/command","value":["sh","-c","set -e; echo starting; while true; do echo working; sleep 10; done"]}]'
kubectl -n cka-ts-06 rollout status deploy/worker
kubectl -n cka-ts-06 logs deploy/worker -f          # working, working...
```

The other correct fix is to give the app its file: a ConfigMap `worker-config` with key `worker.conf`, mounted at `/config`.

## Explanation

| Field or command | What it does | How to check |
| --- | --- | --- |
| `command` | Replaces the image's ENTRYPOINT. Here `sh -c` runs a short script | `get deploy -o yaml` |
| `set -e` | Makes the shell exit as soon as any step fails. `cat` of a missing file fails, so the shell exits with code 1 before the loop starts. Without `set -e`, the script would carry on past the error | logs end at the `cat` error |
| Exit code in `Last State` | 0 means the process finished, 1 means it failed, 137 means killed (often OOM) | `describe pod` |
| `logs --previous` | Logs of the container that just died. Without `--previous` you may see an empty new container | Use it first for CrashLoopBackOff |
| Back-off | The kubelet waits longer between restarts, up to a 5-minute cap (not checked) | `describe pod` Events |

A container that exits with code 0 also loops, because a Deployment's pods have `restartPolicy: Always`. "It finished" and "it failed" both look like CrashLoopBackOff; the exit code tells them apart.

Debug order for CrashLoopBackOff: `logs --previous`, then exit code, then the command and args, then mounts and env vars the app expects, then resource limits (137).

## Break it and redo

```bash
cka/troubleshooting/06-crashloop-bad-command/reset.sh
cka/troubleshooting/06-crashloop-bad-command/setup.sh
cka/troubleshooting/06-crashloop-bad-command/verify.sh   # after your fix
```

Variant: fix it the second way, with a ConfigMap mounted at `/config`, and check `verify.sh` still passes.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Like an EC2 instance whose user data script fails on a missing file from S3, so the service never starts and the Auto Scaling group keeps replacing it. Read the first failure in the boot log, not the last line.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
