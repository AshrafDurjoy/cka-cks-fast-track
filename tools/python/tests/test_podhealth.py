"""Tests for podhealth. Written before podhealth.py. Status: not run."""

import unittest

from tools.python import podhealth


def pod(name, ns="default", phase="Running", ready=True, restarts=0, waiting=None, node="cka-worker"):
    state = {"waiting": {"reason": waiting}} if waiting else {"running": {}}
    return {
        "metadata": {"name": name, "namespace": ns},
        "spec": {"nodeName": node},
        "status": {
            "phase": phase,
            "containerStatuses": [
                {"name": "app", "ready": ready, "restartCount": restarts, "state": state}
            ],
        },
    }


class UnhealthyPods(unittest.TestCase):
    def test_healthy_pod_is_not_reported(self):
        self.assertEqual(podhealth.unhealthy_pods({"items": [pod("ok")]}), [])

    def test_not_ready_pod_is_reported(self):
        out = podhealth.unhealthy_pods({"items": [pod("web", ready=False)]})
        self.assertEqual(out[0]["name"], "web")
        self.assertIn("not ready", out[0]["reasons"])

    def test_waiting_reason_is_reported(self):
        out = podhealth.unhealthy_pods({"items": [pod("crash", ready=False, waiting="CrashLoopBackOff")]})
        self.assertIn("CrashLoopBackOff", out[0]["reasons"])

    def test_restarts_at_threshold_are_reported(self):
        out = podhealth.unhealthy_pods({"items": [pod("flappy", restarts=3)]}, min_restarts=3)
        self.assertIn("3 restarts", out[0]["reasons"])

    def test_restarts_below_threshold_are_ignored(self):
        self.assertEqual(podhealth.unhealthy_pods({"items": [pod("calm", restarts=2)]}, min_restarts=3), [])

    def test_pending_pod_is_reported(self):
        p = pod("stuck", phase="Pending", ready=False)
        p["status"].pop("containerStatuses")
        out = podhealth.unhealthy_pods({"items": [p]})
        self.assertIn("phase Pending", out[0]["reasons"])

    def test_succeeded_job_pod_is_ignored(self):
        p = pod("job-1", phase="Succeeded", ready=False)
        self.assertEqual(podhealth.unhealthy_pods({"items": [p]}), [])


class GpuCapacity(unittest.TestCase):
    def node(self, name, gpus):
        return {"metadata": {"name": name}, "status": {"allocatable": {"nvidia.com/gpu": str(gpus)} if gpus else {}}}

    def gpu_pod(self, name, node, gpus, phase="Running"):
        return {
            "metadata": {"name": name, "namespace": "ml"},
            "spec": {"nodeName": node, "containers": [{"resources": {"limits": {"nvidia.com/gpu": str(gpus)}}}]},
            "status": {"phase": phase},
        }

    def test_counts_requested_against_allocatable(self):
        nodes = {"items": [self.node("gpu-a", 4), self.node("cpu-a", 0)]}
        pods = {"items": [self.gpu_pod("m1", "gpu-a", 1), self.gpu_pod("m2", "gpu-a", 2)]}
        rows = podhealth.gpu_capacity(nodes, pods)
        self.assertEqual(rows, [{"node": "gpu-a", "allocatable": 4, "requested": 3, "free": 1}])

    def test_finished_pods_do_not_hold_gpus(self):
        nodes = {"items": [self.node("gpu-a", 1)]}
        pods = {"items": [self.gpu_pod("done", "gpu-a", 1, phase="Succeeded")]}
        self.assertEqual(podhealth.gpu_capacity(nodes, pods)[0]["requested"], 0)


if __name__ == "__main__":
    unittest.main()
