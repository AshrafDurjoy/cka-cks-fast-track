"""Tests for dns_scale.py, written first. Run: python3 cka/networking/14-dns-autoscaling/tests/test_dns_scale.py
Status: run on the work Mac, offline. The cluster-proportional-autoscaler itself was never run. The linear formula and the ladder format come from the
AKS CoreDNS autoscaling page (opened). The first-step rule of the ladder, min, max and preventSinglePointFailure are from memory, not checked.
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import dns_scale as ds  # noqa: E402

AKS_LADDER = {"coresToReplicas": [[1, 2], [512, 3], [1024, 4], [2048, 5]], "nodesToReplicas": [[1, 2], [8, 3], [16, 4], [32, 5]]}


def codes(findings):
    return sorted(f.code for f in findings)


class Linear(unittest.TestCase):
    cfg = {"coresPerReplica": 256, "nodesPerReplica": 16, "min": 2}

    def test_nodes_drive_the_result(self):
        self.assertEqual(ds.replicas_linear(self.cfg, nodes=100, cores=400), 7)

    def test_cores_drive_the_result(self):
        self.assertEqual(ds.replicas_linear(self.cfg, nodes=10, cores=2048), 8)

    def test_ceiling_not_rounding(self):
        self.assertEqual(ds.replicas_linear({"coresPerReplica": 100, "nodesPerReplica": 100}, nodes=1, cores=101), 2)

    def test_min_applies(self):
        self.assertEqual(ds.replicas_linear(self.cfg, nodes=1, cores=2), 2)

    def test_max_applies(self):
        self.assertEqual(ds.replicas_linear({**self.cfg, "max": 5}, nodes=1000, cores=4000), 5)

    def test_only_nodes_per_replica_set(self):
        self.assertEqual(ds.replicas_linear({"nodesPerReplica": 4}, nodes=9, cores=100), 3)

    def test_only_cores_per_replica_set(self):
        self.assertEqual(ds.replicas_linear({"coresPerReplica": 8}, nodes=9, cores=20), 3)

    def test_prevent_single_point_failure_gives_two_on_a_real_cluster(self):
        c = {"nodesPerReplica": 100, "preventSinglePointFailure": True}
        self.assertEqual(ds.replicas_linear(c, nodes=5, cores=20), 2)

    def test_prevent_single_point_failure_leaves_one_node_alone(self):
        c = {"nodesPerReplica": 100, "preventSinglePointFailure": True}
        self.assertEqual(ds.replicas_linear(c, nodes=1, cores=4), 1)

    def test_zero_nodes_gives_min(self):
        self.assertEqual(ds.replicas_linear(self.cfg, nodes=0, cores=0), 2)


class Ladder(unittest.TestCase):
    def test_aks_example_ten_nodes(self):
        self.assertEqual(ds.replicas_ladder(AKS_LADDER, nodes=10, cores=40), 3)

    def test_step_boundaries_are_inclusive(self):
        self.assertEqual(ds.replicas_ladder(AKS_LADDER, nodes=8, cores=1), 3)
        self.assertEqual(ds.replicas_ladder(AKS_LADDER, nodes=7, cores=1), 2)

    def test_max_of_the_two_tables(self):
        self.assertEqual(ds.replicas_ladder(AKS_LADDER, nodes=2, cores=1500), 4)

    def test_beyond_the_last_step(self):
        self.assertEqual(ds.replicas_ladder(AKS_LADDER, nodes=500, cores=100), 5)

    def test_below_the_first_step_is_zero_then_min(self):
        c = {"coresToReplicas": [[10, 3]], "nodesToReplicas": [[10, 3]]}
        self.assertEqual(ds.replicas_ladder(c, nodes=2, cores=4), 0)

    def test_one_table_only(self):
        self.assertEqual(ds.replicas_ladder({"nodesToReplicas": [[1, 2], [4, 3]]}, nodes=5, cores=999), 3)


class Parsing(unittest.TestCase):
    def test_configmap_yaml_with_ladder(self):
        text = "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: coredns-autoscaler}\ndata:\n  ladder: '" + json.dumps(AKS_LADDER) + "'\n"
        mode, cfg = ds.parse_configmap(text)
        self.assertEqual(mode, "ladder")
        self.assertEqual(cfg["nodesToReplicas"][1], [8, 3])

    def test_configmap_with_linear(self):
        text = "data:\n  linear: '{\"coresPerReplica\":256,\"nodesPerReplica\":16,\"min\":2}'\n"
        mode, cfg = ds.parse_configmap(text)
        self.assertEqual((mode, cfg["nodesPerReplica"]), ("linear", 16))

    def test_plain_json_with_a_mode_key(self):
        mode, cfg = ds.parse_configmap('{"linear": {"nodesPerReplica": 8}}')
        self.assertEqual((mode, cfg["nodesPerReplica"]), ("linear", 8))

    def test_both_modes_set_prefers_linear_and_says_so(self):
        mode, cfg = ds.parse_configmap(json.dumps({"data": {"linear": json.dumps({"nodesPerReplica": 8}), "ladder": json.dumps(AKS_LADDER)}}))
        self.assertEqual(mode, "linear")
        self.assertIn("both", cfg.get("_note", ""))

    def test_neither_mode_is_an_error(self):
        with self.assertRaises(ValueError):
            ds.parse_configmap("data: {other: x}\n")

    def test_bad_inner_json(self):
        with self.assertRaises(ValueError):
            ds.parse_configmap("data:\n  linear: '{oops'\n")

    def test_empty(self):
        with self.assertRaises(ValueError):
            ds.parse_configmap("")


class LintLinear(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(ds.lint("linear", {"coresPerReplica": 256, "nodesPerReplica": 16, "min": 2}), [])

    def test_no_per_replica_value_is_an_error(self):
        self.assertEqual(codes(ds.lint("linear", {"min": 2})), ["no-ratio"])

    def test_non_positive_ratio(self):
        self.assertEqual(codes(ds.lint("linear", {"nodesPerReplica": 0, "min": 2})), ["bad-value"])

    def test_string_ratio(self):
        self.assertEqual(codes(ds.lint("linear", {"nodesPerReplica": "many", "min": 2})), ["bad-value"])

    def test_min_below_two_is_warned(self):
        self.assertEqual(codes(ds.lint("linear", {"nodesPerReplica": 16, "min": 1})), ["min-below-two"])

    def test_missing_min_is_warned(self):
        self.assertEqual(codes(ds.lint("linear", {"nodesPerReplica": 16})), ["min-below-two"])

    def test_max_below_min_is_an_error(self):
        self.assertEqual(codes(ds.lint("linear", {"nodesPerReplica": 16, "min": 3, "max": 2})), ["max-below-min"])

    def test_unknown_key_is_warned(self):
        self.assertEqual(codes(ds.lint("linear", {"nodesPerReplica": 16, "min": 2, "nodePerReplica": 5})), ["unknown-key"])


class LintLadder(unittest.TestCase):
    def test_aks_example_is_clean(self):
        self.assertEqual(ds.lint("ladder", AKS_LADDER), [])

    def test_no_tables(self):
        self.assertEqual(codes(ds.lint("ladder", {})), ["no-ratio"])

    def test_thresholds_must_increase(self):
        c = {"nodesToReplicas": [[1, 2], [8, 3], [8, 4]]}
        self.assertEqual(codes(ds.lint("ladder", c)), ["not-increasing"])

    def test_unsorted_thresholds(self):
        c = {"nodesToReplicas": [[1, 2], [16, 3], [8, 4]]}
        self.assertIn("not-increasing", codes(ds.lint("ladder", c)))

    def test_replicas_that_go_down_are_warned(self):
        c = {"nodesToReplicas": [[1, 2], [8, 4], [16, 3]]}
        self.assertEqual(codes(ds.lint("ladder", c)), ["replicas-drop"])

    def test_first_step_with_one_replica_is_warned(self):
        c = {"nodesToReplicas": [[1, 1], [8, 3]]}
        self.assertEqual(codes(ds.lint("ladder", c)), ["min-below-two"])

    def test_gap_before_first_step_is_warned(self):
        c = {"nodesToReplicas": [[4, 2], [8, 3]]}
        self.assertEqual(codes(ds.lint("ladder", c)), ["ladder-gap"])

    def test_bad_entry_shape(self):
        c = {"nodesToReplicas": [[1, 2], [8]]}
        self.assertEqual(codes(ds.lint("ladder", c)), ["bad-value"])

    def test_non_list_table(self):
        self.assertEqual(codes(ds.lint("ladder", {"nodesToReplicas": "x"})), ["bad-value"])


class Table(unittest.TestCase):
    def test_rows_for_sizes(self):
        rows = ds.table("ladder", AKS_LADDER, cores_per_node=4, sizes=[1, 8, 100])
        self.assertEqual([(r["nodes"], r["cores"], r["replicas"]) for r in rows], [(1, 4, 2), (8, 32, 3), (100, 400, 5)])

    def test_dns_queries_per_replica_is_not_invented(self):
        rows = ds.table("linear", {"nodesPerReplica": 16, "min": 2}, cores_per_node=4, sizes=[16])
        self.assertNotIn("qps", rows[0])


class Cli(unittest.TestCase):
    def run_cli(self, text, *args):
        import io
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as t:
            t.write(text)
        try:
            out = io.StringIO()
            return ds.main([t.name, *args], out=out), out.getvalue()
        finally:
            os.unlink(t.name)

    def test_clean_ladder_prints_table(self):
        rc, out = self.run_cli("data:\n  ladder: '" + json.dumps(AKS_LADDER) + "'\n", "--nodes", "1,10,100", "--cores-per-node", "4")
        self.assertEqual(rc, 0)
        self.assertIn("100", out)

    def test_error_exit_one(self):
        rc, out = self.run_cli('{"linear": {"min": 2}}')
        self.assertEqual(rc, 1)
        self.assertIn("no-ratio", out)

    def test_bad_nodes_list_is_exit_two(self):
        rc, _ = self.run_cli('{"linear": {"nodesPerReplica": 8, "min": 2}}', "--nodes", "a,b")
        self.assertEqual(rc, 2)

    def test_missing_file_is_exit_two(self):
        import io
        self.assertEqual(ds.main(["/nonexistent.yaml"], out=io.StringIO()), 2)

    def test_no_arguments_is_exit_two(self):
        import io
        self.assertEqual(ds.main([], out=io.StringIO()), 2)

    def test_unparseable_configmap_is_exit_two(self):
        rc, _ = self.run_cli("data: {other: x}\n")
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
