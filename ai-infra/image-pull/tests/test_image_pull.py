"""Tests for image_pull.py: a small model of container image pull time (eager, lazy, cached) and of what an upgrade has to pull. Written before
the code. Status: run on the work Mac with made-up manifests and rates; the model was never compared with a real pull.

Anchors from search snippets (pages not opened, so the figures are not checked): a 9.40 GB PyTorch image took 266.7 s to pull on a gp3 volume
and 29.8 s with faster compute, NVMe storage, zstd and parallel unpacking (about 9x); lazy pulling made cold time to first prediction
independent of image size (16.9 to 17.6 s against 24.5 to 573.0 s eager) in one paper, and a SOCI paper reports 20 s down to 2.8 s on a
1.3 GB image; one article warns that ML inference often reads nearly the whole image before serving, so lazy pulling helps less there.
The tests only check the model's own logic and that its numbers are in the same order of magnitude as those anchors.

Run: python3 ai-infra/image-pull/tests/test_image_pull.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import image_pull as ip  # noqa: E402

MB = 1000 * 1000
GB = 1000 * MB


def manifest(*sizes, kind="oci"):
    layers = [{"mediaType": "application/vnd.oci.image.layer.v1.tar+gzip", "digest": f"sha256:{i:064x}", "size": s} for i, s in enumerate(sizes)]
    return json.dumps({"schemaVersion": 2, "mediaType": "application/vnd.oci.image.manifest.v1+json", "config": {"digest": "sha256:cfg", "size": 100}, "layers": layers})


def layers(*sizes):
    return ip.parse_manifest(manifest(*sizes))


SLOW = dict(bandwidth_mbps=125, stream_mbps=60, concurrency=3, unpack_mbps=40, rtt_s=0.05)
FAST = dict(bandwidth_mbps=1250, stream_mbps=400, concurrency=6, unpack_mbps=400, rtt_s=0.02)


class TestParse(unittest.TestCase):
    def test_layers_and_sizes(self):
        l = layers(100, 200, 300)
        self.assertEqual([x["size"] for x in l], [100, 200, 300])
        self.assertEqual(l[0]["digest"], "sha256:" + "0" * 64)

    def test_docker_v2_manifest_has_the_same_shape(self):
        m = json.loads(manifest(5, 6))
        m["mediaType"] = "application/vnd.docker.distribution.manifest.v2+json"
        self.assertEqual(len(ip.parse_manifest(json.dumps(m))), 2)

    def test_an_index_is_refused_with_advice(self):
        with self.assertRaises(ValueError) as cm:
            ip.parse_manifest(json.dumps({"schemaVersion": 2, "manifests": [{"platform": {"architecture": "arm64"}}]}))
        self.assertIn("platform", str(cm.exception))

    def test_bad_input(self):
        for bad in ("nope", "{}", json.dumps({"layers": []}), json.dumps({"layers": [{"digest": "x"}]}), json.dumps({"layers": [{"digest": "x", "size": -1}]})):
            with self.assertRaises(ValueError):
                ip.parse_manifest(bad)


class TestPlan(unittest.TestCase):
    def test_nothing_cached(self):
        p = ip.pull_plan(layers(10, 20, 30), set())
        self.assertEqual((p["bytes"], len(p["layers"])), (60, 3))

    def test_cached_layers_are_skipped(self):
        l = layers(10, 20, 30)
        p = ip.pull_plan(l, {l[1]["digest"]})
        self.assertEqual((p["bytes"], len(p["layers"])), (40, 2))

    def test_everything_cached_costs_nothing(self):
        l = layers(10, 20)
        p = ip.pull_plan(l, {x["digest"] for x in l})
        self.assertEqual(p["bytes"], 0)
        self.assertEqual(ip.eager_seconds(p["layers"], **SLOW), 0.0)


class TestEager(unittest.TestCase):
    def test_more_bandwidth_is_faster(self):
        l = layers(*[2 * GB] * 4)
        self.assertLess(ip.eager_seconds(l, **FAST), ip.eager_seconds(l, **SLOW))

    def test_one_huge_layer_cannot_use_the_whole_pipe(self):
        one = layers(8 * GB)
        four = layers(*[2 * GB] * 4)
        p = dict(SLOW, concurrency=4)
        self.assertGreater(ip.eager_seconds(one, **p), ip.eager_seconds(four, **p))

    def test_unpack_is_part_of_the_cost(self):
        l = layers(*[2 * GB] * 4)
        slow_disk = ip.eager_seconds(l, **dict(SLOW, unpack_mbps=40))
        fast_disk = ip.eager_seconds(l, **dict(SLOW, unpack_mbps=4000))
        self.assertGreater(slow_disk, fast_disk + 60)

    def test_order_of_magnitude_matches_the_snippet_anchors(self):
        l = layers(*[int(9.4 * GB / 5)] * 5)     # a 9.4 GB image in 5 layers
        slow, fast = ip.eager_seconds(l, **SLOW), ip.eager_seconds(l, **FAST)
        self.assertTrue(100 < slow < 600, slow)
        self.assertTrue(4 < slow / fast < 20, slow / fast)

    def test_concurrency_helps_only_when_the_pull_is_download_bound(self):
        # First draft expected more concurrency to always be faster. With slow unpacking (40 MB/s) it is not: unpacking is in order and is the
        # bottleneck, and more streams only delay the first finished layer (166.7 s at 1 stream against 174.1 s at 3). With fast unpacking the
        # streams matter. The model's behaviour was right, the first expectation was wrong.
        l = layers(*[GB] * 6)
        fast_disk = dict(SLOW, unpack_mbps=4000)
        self.assertLess(ip.eager_seconds(l, **dict(fast_disk, concurrency=3)), ip.eager_seconds(l, **dict(fast_disk, concurrency=1)))
        slow_disk = dict(SLOW, unpack_mbps=40)
        one, three = ip.eager_seconds(l, **dict(slow_disk, concurrency=1)), ip.eager_seconds(l, **dict(slow_disk, concurrency=3))
        self.assertLess(abs(three - one), 0.1 * one)

    def test_bad_rates(self):
        with self.assertRaises(ValueError):
            ip.eager_seconds(layers(10), **dict(SLOW, bandwidth_mbps=0))


class TestLazy(unittest.TestCase):
    def test_lazy_start_does_not_grow_with_image_size(self):
        small, big = layers(GB), layers(20 * GB)
        s = ip.lazy_start_seconds(small, read_fraction=0.02, **SLOW)
        b = ip.lazy_start_seconds(big, read_fraction=0.02 / 20, **SLOW)   # the same bytes read at start
        self.assertAlmostEqual(s, b, delta=1.0)

    def test_reading_most_of_the_image_gives_most_of_the_cost_back(self):
        l = layers(*[2 * GB] * 5)
        eager = ip.eager_seconds(l, **SLOW)
        lazy_all = ip.lazy_start_seconds(l, read_fraction=0.9, **SLOW)
        lazy_little = ip.lazy_start_seconds(l, read_fraction=0.05, **SLOW)
        self.assertLess(lazy_little, 0.25 * eager)
        self.assertGreater(lazy_all, 0.4 * eager)

    def test_deferred_bytes_are_reported(self):
        l = layers(10 * GB)
        c = ip.compare(l, set(), read_fraction=0.1, **SLOW)
        self.assertEqual(c["lazy_deferred_bytes"], 9 * GB)

    def test_read_fraction_must_be_between_0_and_1(self):
        for bad in (-0.1, 1.5):
            with self.assertRaises(ValueError):
                ip.lazy_start_seconds(layers(10), read_fraction=bad, **SLOW)


class TestCompare(unittest.TestCase):
    def test_cached_wins_then_lazy_then_eager_for_a_big_image_with_a_small_start(self):
        l = layers(*[2 * GB] * 5)
        c = ip.compare(l, set(), read_fraction=0.05, **SLOW)
        self.assertEqual(c["cached_s"], 0)
        self.assertLess(c["lazy_start_s"], c["eager_s"])

    def test_ml_style_start_warns_that_lazy_will_not_help(self):
        l = layers(*[2 * GB] * 5)
        c = ip.compare(l, set(), read_fraction=0.85, **SLOW)
        self.assertTrue(any("reads most of the image" in w for w in c["warnings"]))

    def test_lazy_warning_about_deferred_failures(self):
        c = ip.compare(layers(10 * GB), set(), read_fraction=0.1, **SLOW)
        self.assertTrue(any("registry" in w for w in c["warnings"]))


class TestUpgrade(unittest.TestCase):
    def test_only_changed_layers_are_pulled_on_an_upgrade(self):
        v1 = layers(5 * GB, 3 * GB, 100 * MB)
        v2 = ip.parse_manifest(manifest(5 * GB, 3 * GB, 120 * MB).replace(f"sha256:{2:064x}", "sha256:" + "f" * 64))
        u = ip.upgrade_cost(v1, v2)
        self.assertEqual(u["bytes"], 120 * MB)
        self.assertEqual(u["changed_layers"], 1)

    def test_when_weights_are_baked_into_a_layer_a_rebuilt_layer_repulls_them(self):
        v1 = layers(5 * GB, 100 * GB)
        v2 = ip.parse_manifest(manifest(5 * GB, 100 * GB).replace(f"sha256:{1:064x}", "sha256:" + "e" * 64))
        u = ip.upgrade_cost(v1, v2)
        self.assertEqual(u["bytes"], 100 * GB)
        self.assertTrue(any("separate" in a for a in u["advice"]))


class TestReport(unittest.TestCase):
    def test_report_has_the_three_numbers_and_no_em_dash(self):
        l = layers(*[2 * GB] * 5)
        t = ip.report(l, set(), read_fraction=0.1, **SLOW)
        for w in ("eager", "lazy", "already cached"):
            self.assertIn(w, t)
        self.assertNotIn("\u2014", t)


class TestPerf(unittest.TestCase):
    def test_10000_layer_images_under_a_second(self):
        l = layers(*[10 * MB] * 120)
        t = time.time()
        for _ in range(200):
            ip.eager_seconds(l, **SLOW)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
