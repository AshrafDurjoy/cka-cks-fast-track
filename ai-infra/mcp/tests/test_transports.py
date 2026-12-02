"""Tests for the transports, the kubectl backend and RBAC. Written before them. Status: not run.

Run: python3 ai-infra/mcp/tests/test_transports.py   (stdlib; the RBAC test skips without PyYAML)
"""

import io
import json
import os
import subprocess
import sys
import threading
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import http_server  # noqa: E402
import kube  # noqa: E402
import mcp_server  # noqa: E402
import stdio  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

ISS = "https://idp.example.test"
CLUSTER = {"pods": {"demo": [{"name": "web-1", "phase": "Running"}]}, "events": {"demo": []}}
TOKENS = {"t-sre": {"iss": ISS, "sub": "alice", "role": "sre"}}


class Http(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = []
        cls.srv = http_server.serve(mcp_server.Server(CLUSTER, ISS, cls.audit.append), TOKENS)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}/mcp"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def post(self, body, token="t-sre"):
        h = {"Content-Type": "application/json"}
        if token:
            h["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), headers=h, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_tool_call_over_http(self):
        code, r = self.post({"jsonrpc": "2.0", "id": 7, "method": "tools/call",
                             "params": {"name": "list_pods", "arguments": {"namespace": "demo"}}})
        self.assertEqual((code, r["id"]), (200, 7))
        self.assertIn("web-1", r["result"]["content"][0]["text"])

    def test_no_token_401(self):
        self.assertEqual(self.post({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, token=None)[0], 401)
        self.assertEqual(self.post({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, token="guess")[0], 401)

    def test_binds_loopback(self):
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")
        self.assertEqual(http_server.Server.request_queue_size, 128)


class Stdio(unittest.TestCase):
    def test_lines_in_lines_out_and_notifications_ignored(self):
        srv = mcp_server.Server(CLUSTER, ISS, lambda r: None)
        inp = io.StringIO("\n".join([
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}),
            "not json",
        ]) + "\n")
        out = io.StringIO()
        stdio.run(srv, TOKENS["t-sre"], inp, out)
        lines = [json.loads(x) for x in out.getvalue().splitlines()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0]["id"], 1)
        self.assertEqual(lines[1]["error"]["code"], -32700)


class Kube(unittest.TestCase):
    def test_argv_is_a_list_with_fixed_context_and_read_only_verb(self):
        seen = []

        def fake_run(argv, **kw):
            seen.append((argv, kw))
            out = {"items": [{"metadata": {"name": "api-1"}, "status": {"phase": "Running"}}]}
            return subprocess.CompletedProcess(argv, 0, json.dumps(out), "")

        k = kube.KubeCluster("kind-cka", run=fake_run)
        self.assertEqual(k["pods"].get("payments"), [{"name": "api-1", "phase": "Running"}])
        argv, kw = seen[0]
        self.assertEqual(argv, ["kubectl", "--context", "kind-cka", "-n", "payments", "get", "pods", "-o", "json"])
        self.assertNotIn("shell", kw)

    def test_kubectl_failure_is_reported_not_raised(self):
        k = kube.KubeCluster("x", run=lambda argv, **kw: subprocess.CompletedProcess(argv, 1, "", "forbidden"))
        self.assertEqual(k["events"].get("payments")[0]["error"], "kubectl failed")


@unittest.skipUnless(yaml, "PyYAML not installed")
class Rbac(unittest.TestCase):
    def test_role_is_read_only_pods_and_events(self):
        with open(os.path.join(HERE, "deploy", "rbac.yaml")) as f:
            docs = list(yaml.safe_load_all(f))
        (role,) = [d for d in docs if d["kind"] == "Role"]
        for rule in role["rules"]:
            self.assertTrue(set(rule["verbs"]) <= {"get", "list"})
            self.assertTrue(set(rule["resources"]) <= {"pods", "events"})
        self.assertFalse(any(d["kind"] == "ClusterRoleBinding" for d in docs))


if __name__ == "__main__":
    unittest.main()
