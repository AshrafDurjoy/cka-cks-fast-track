"""Tests for evict_cfg.py, written first. Run: python3 cka/cluster-admin/14-kubelet-eviction/tests/test_evict_cfg.py
Status: run on the work Mac, offline. The kubelet is not installed here, so what the kubelet itself accepts or rejects was NOT run.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import evict_cfg as ec  # noqa: E402

GI = 1024 ** 3
MI = 1024 ** 2


def codes(findings):
    return sorted(f.code for f in findings)


def cfg(**kw):
    base = {"kubeReserved": {"memory": "500Mi"}, "systemReserved": {"memory": "500Mi"}}
    base.update(kw)
    return base


class Quantities(unittest.TestCase):
    def test_binary_suffixes(self):
        self.assertEqual(ec.parse_quantity("100Mi"), 100 * MI)
        self.assertEqual(ec.parse_quantity("1Gi"), GI)
        self.assertEqual(ec.parse_quantity("2Ki"), 2048)

    def test_decimal_suffixes(self):
        self.assertEqual(ec.parse_quantity("500M"), 500_000_000)
        self.assertEqual(ec.parse_quantity("1G"), 1_000_000_000)

    def test_plain_bytes(self):
        self.assertEqual(ec.parse_quantity("1048576"), 1048576)

    def test_fraction(self):
        self.assertEqual(ec.parse_quantity("1.5Gi"), int(1.5 * GI))

    def test_bad_quantity(self):
        for bad in ("", "lots", "10Qi", "-1Mi", "Mi"):
            with self.assertRaises(ValueError, msg=bad):
                ec.parse_quantity(bad)

    def test_threshold_percent(self):
        self.assertEqual(ec.parse_threshold("10%"), ("pct", 0.10))

    def test_threshold_absolute(self):
        self.assertEqual(ec.parse_threshold("100Mi"), ("abs", 100 * MI))

    def test_threshold_percent_out_of_range(self):
        for bad in ("0%", "101%", "-5%", "x%"):
            with self.assertRaises(ValueError, msg=bad):
                ec.parse_threshold(bad)


class Checks(unittest.TestCase):
    def test_clean_config(self):
        c = cfg(evictionHard={"memory.available": "200Mi"}, evictionSoft={"memory.available": "500Mi"},
                evictionSoftGracePeriod={"memory.available": "1m30s"})
        self.assertEqual(ec.check(c), [])

    def test_soft_without_grace_period_is_an_error(self):
        f = ec.check(cfg(evictionSoft={"memory.available": "500Mi"}))
        self.assertEqual(codes(f), ["soft-no-grace"])
        self.assertEqual(f[0].level, "error")

    def test_grace_period_without_soft_threshold(self):
        f = ec.check(cfg(evictionSoftGracePeriod={"memory.available": "1m"}))
        self.assertEqual(codes(f), ["grace-no-soft"])

    def test_unknown_signal_is_a_warning(self):
        f = ec.check(cfg(evictionHard={"memory.avalable": "100Mi"}))
        self.assertEqual(codes(f), ["unknown-signal"])
        self.assertEqual(f[0].level, "warn")

    def test_known_signals_pass(self):
        sig = ["memory.available", "nodefs.available", "nodefs.inodesFree", "imagefs.available", "imagefs.inodesFree", "pid.available"]
        c = cfg(evictionHard={s: "10%" for s in sig if s != "memory.available"} | {"memory.available": "100Mi"})
        self.assertEqual(ec.check(c), [])

    def test_bad_threshold_value(self):
        self.assertEqual(codes(ec.check(cfg(evictionHard={"memory.available": "lots"}))), ["bad-value"])

    def test_bad_grace_duration(self):
        c = cfg(evictionSoft={"memory.available": "500Mi"}, evictionSoftGracePeriod={"memory.available": "soon"})
        self.assertEqual(codes(ec.check(c)), ["bad-value"])

    def test_hard_memory_zero_is_warned(self):
        self.assertEqual(codes(ec.check(cfg(evictionHard={"memory.available": "0"}))), ["hard-off"])

    def test_hard_memory_zero_percent_text_is_warned(self):
        self.assertEqual(codes(ec.check(cfg(evictionHard={"memory.available": "0Mi"}))), ["hard-off"])

    def test_soft_below_hard_never_acts_first(self):
        c = cfg(evictionHard={"memory.available": "500Mi"}, evictionSoft={"memory.available": "200Mi"},
                evictionSoftGracePeriod={"memory.available": "1m"})
        self.assertEqual(codes(ec.check(c)), ["soft-below-hard"])

    def test_soft_equal_to_hard_is_warned(self):
        c = cfg(evictionHard={"memory.available": "500Mi"}, evictionSoft={"memory.available": "500Mi"},
                evictionSoftGracePeriod={"memory.available": "1m"})
        self.assertEqual(codes(ec.check(c)), ["soft-below-hard"])

    def test_mixed_percent_and_absolute_are_not_compared_without_capacity(self):
        c = cfg(evictionHard={"memory.available": "10%"}, evictionSoft={"memory.available": "200Mi"},
                evictionSoftGracePeriod={"memory.available": "1m"})
        self.assertEqual(ec.check(c), [])

    def test_mixed_percent_and_absolute_are_compared_with_capacity(self):
        c = cfg(evictionHard={"memory.available": "10%"}, evictionSoft={"memory.available": "200Mi"},
                evictionSoftGracePeriod={"memory.available": "1m"})
        self.assertEqual(codes(ec.check(c, memory_bytes=16 * GI)), ["soft-below-hard"])

    def test_no_reservations_is_warned(self):
        self.assertEqual(codes(ec.check({"evictionHard": {"memory.available": "100Mi"}})), ["no-reserved"])

    def test_only_kube_reserved_still_warns_about_system(self):
        self.assertEqual(codes(ec.check({"kubeReserved": {"memory": "1Gi"}})), ["no-system-reserved"])

    def test_max_pod_grace_missing_with_soft_is_info(self):
        c = cfg(evictionSoft={"memory.available": "500Mi"}, evictionSoftGracePeriod={"memory.available": "1m"})
        self.assertEqual(ec.check(c), [])

    def test_reservation_larger_than_node_is_an_error(self):
        c = cfg(kubeReserved={"memory": "12Gi"}, systemReserved={"memory": "6Gi"})
        f = ec.check(c, memory_bytes=16 * GI)
        self.assertEqual(codes(f), ["no-room"])
        self.assertEqual(f[0].level, "error")

    def test_bad_reserved_value(self):
        self.assertEqual(codes(ec.check(cfg(kubeReserved={"memory": "heaps"}))), ["bad-value"])

    def test_not_a_mapping(self):
        self.assertEqual(codes(ec.check(cfg(evictionHard=["memory.available"]))), ["bad-shape"])


class Allocatable(unittest.TestCase):
    def test_formula(self):
        c = cfg(evictionHard={"memory.available": "200Mi"})
        a = ec.allocatable(c, 16 * GI)
        self.assertEqual(a["allocatable"], 16 * GI - 500 * MI - 500 * MI - 200 * MI)
        self.assertEqual(a["hard_source"], "config")

    def test_percent_hard_threshold(self):
        a = ec.allocatable(cfg(evictionHard={"memory.available": "10%"}), 10 * GI)
        self.assertEqual(a["eviction"], int(0.10 * 10 * GI))

    def test_default_hard_threshold_is_flagged_as_assumed(self):
        a = ec.allocatable(cfg(), 16 * GI)
        self.assertEqual(a["eviction"], 100 * MI)
        self.assertEqual(a["hard_source"], "assumed default, not checked")

    def test_no_reservations(self):
        a = ec.allocatable({}, 8 * GI)
        self.assertEqual(a["allocatable"], 8 * GI - 100 * MI)

    def test_never_negative(self):
        a = ec.allocatable(cfg(kubeReserved={"memory": "20Gi"}), 16 * GI)
        self.assertEqual(a["allocatable"], 0)


class Loading(unittest.TestCase):
    def test_kubelet_configuration_object(self):
        d = ec.load_config("apiVersion: kubelet.config.k8s.io/v1beta1\nkind: KubeletConfiguration\nevictionHard:\n  memory.available: 150Mi\n")
        self.assertEqual(d["evictionHard"]["memory.available"], "150Mi")

    def test_configz_json_wrapper(self):
        d = ec.load_config('{"kubeletconfig": {"evictionHard": {"memory.available": "100Mi"}}}')
        self.assertEqual(d["evictionHard"]["memory.available"], "100Mi")

    def test_empty_file(self):
        with self.assertRaises(ValueError):
            ec.load_config("")

    def test_scalar_file(self):
        with self.assertRaises(ValueError):
            ec.load_config("hello")


class Cli(unittest.TestCase):
    def run_cli(self, text, *args):
        import io
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as t:
            t.write(text)
        try:
            out = io.StringIO()
            rc = ec.main([t.name, *args], out=out)
            return rc, out.getvalue()
        finally:
            os.unlink(t.name)

    def test_clean_exit_zero_and_prints_allocatable(self):
        rc, out = self.run_cli("evictionHard:\n  memory.available: 200Mi\nkubeReserved: {memory: 500Mi}\nsystemReserved: {memory: 500Mi}\n", "--memory", "16Gi")
        self.assertEqual(rc, 0)
        self.assertIn("allocatable", out)

    def test_error_exit_one(self):
        rc, out = self.run_cli("evictionSoft:\n  memory.available: 500Mi\n")
        self.assertEqual(rc, 1)
        self.assertIn("soft-no-grace", out)

    def test_bad_memory_flag_is_exit_two(self):
        rc, _ = self.run_cli("{}\n", "--memory", "lots")
        self.assertEqual(rc, 2)

    def test_missing_file_is_exit_two(self):
        import io
        self.assertEqual(ec.main(["/nonexistent.yaml"], out=io.StringIO()), 2)

    def test_no_arguments_is_exit_two(self):
        import io
        self.assertEqual(ec.main([], out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
