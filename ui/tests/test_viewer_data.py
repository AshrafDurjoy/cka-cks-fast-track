"""Unit tests for ui/viewer_data.py. Written before the code.

Most tests read the real repo files, so they also catch a doc whose table
layout changed. A few use small made-up text to pin the parser.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "ui"))
import viewer_data as vd  # noqa: E402


class TestTableParser(unittest.TestCase):
    TEXT = (
        "intro\n\n| A | B | C |\n| --- | --- | --- |\n| 1 | `x/y` | ok |\n"
        "| 2 | b \\| c | |\n\nafter\n| Z |\n"
    )

    def test_first_table_after_header(self):
        rows = vd.parse_md_table(self.TEXT, "| A |")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], {"A": "1", "B": "`x/y`", "C": "ok"})

    def test_escaped_pipe_kept(self):
        rows = vd.parse_md_table(self.TEXT, "| A |")
        self.assertEqual(rows[1]["B"], "b | c")

    def test_missing_header_gives_empty(self):
        self.assertEqual(vd.parse_md_table(self.TEXT, "| Q |"), [])

    def test_first_path(self):
        self.assertEqual(vd.first_path("see `gpu/binpack/` and `x`", ROOT), "gpu/binpack")
        self.assertIsNone(vd.first_path("no path here", ROOT))


class TestBacklog(unittest.TestCase):
    def setUp(self):
        self.items = vd.load_backlog(ROOT)
        self.by_id = {i["id"]: i for i in self.items}

    def test_has_items_b43_to_b95(self):
        for n in range(43, 96):
            self.assertIn("B%d" % n, self.by_id)

    def test_status_is_last_cell(self):
        self.assertEqual(self.by_id["B95"]["status"], "done offline")
        self.assertTrue(self.by_id["B64"]["status"])

    def test_paths_exist(self):
        self.assertEqual(self.by_id["B95"]["path"], "finops/vpa-sim")
        for item in self.items:
            if item["path"]:
                self.assertTrue(os.path.exists(os.path.join(ROOT, item["path"])), item["id"])


class TestTestLevels(unittest.TestCase):
    def test_vpa_levels(self):
        lv = vd.test_levels(ROOT, "finops/vpa-sim")
        self.assertTrue(lv["unit"])
        self.assertTrue(lv["integration"])
        self.assertFalse(lv["functional"])
        self.assertFalse(lv["e2e"])
        self.assertTrue(lv["acceptance"])
        self.assertTrue(lv["performance"])

    def test_missing_path(self):
        lv = vd.test_levels(ROOT, None)
        self.assertFalse(any(lv.values()))


class TestLoop2Index(unittest.TestCase):
    def test_rows(self):
        rows = vd.load_loop2_index(ROOT)
        ids = [r["Item"] for r in rows]
        self.assertIn("B73", ids)
        self.assertIn("B95", ids)
        self.assertIn("Needs the M1 for", rows[0])


class TestRunOrder(unittest.TestCase):
    def test_steps(self):
        rows = vd.load_run_order(ROOT)
        self.assertGreaterEqual(len(rows), 5)
        self.assertEqual(rows[0]["Step"], "0")
        self.assertIn("Needs", rows[0])

    def test_rules_text(self):
        self.assertIn("One cluster at a time", vd.load_run_order_rules(ROOT))


class TestUnchecked(unittest.TestCase):
    def test_counts_from_script(self):
        rows = vd.unchecked_counts(ROOT, top=10)
        self.assertTrue(1 <= len(rows) <= 10)
        self.assertTrue(all(r["count"] > 0 for r in rows))
        self.assertEqual(rows, sorted(rows, key=lambda r: -r["count"]))
        self.assertFalse(rows[0]["file"].startswith("./"))

    def test_lines_for_file(self):
        lines = vd.unchecked_lines(ROOT, "finops/vpa-sim/README.md")
        self.assertTrue(lines)
        self.assertTrue(all("not checked" in t.lower() or "from memory" in t.lower()
                            or "not verified" in t.lower() for _, t in lines))

    def test_lines_refuse_outside_repo(self):
        with self.assertRaises(ValueError):
            vd.unchecked_lines(ROOT, "../../etc/passwd")


class TestTools(unittest.TestCase):
    def test_registry_scripts_exist(self):
        for name, t in vd.TOOLS.items():
            self.assertTrue(os.path.isfile(os.path.join(ROOT, t["script"])), name)
            self.assertTrue(vd.tool_fixtures(ROOT, name), name)

    def test_run_drain_checker_on_broken_fixture(self):
        fx = vd.tool_fixtures(ROOT, "Drain blockers (PDB)")
        broken = [f for f in fx if f.endswith("broken.json")][0]
        with open(os.path.join(ROOT, broken)) as f:
            code, out, err = vd.run_tool(ROOT, "Drain blockers (PDB)", f.read())
        self.assertEqual(code, 1)
        self.assertTrue(out.strip())

    def test_run_vpa_on_fixture_file_mode(self):
        with open(os.path.join(ROOT, "finops/vpa-sim/fixtures/steady.json")) as f:
            code, out, _ = vd.run_tool(ROOT, "VPA recommendation", f.read())
        self.assertEqual(code, 0)
        self.assertIn("cpu_target_milli", out)

    def test_unknown_tool(self):
        with self.assertRaises(KeyError):
            vd.run_tool(ROOT, "nope", "")

    def test_bad_input_does_not_raise(self):
        code, _, _ = vd.run_tool(ROOT, "VPA recommendation", "not json")
        self.assertNotEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
