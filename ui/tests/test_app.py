"""Page tests for ui/app.py with Streamlit's AppTest. They run the real page
code (every tab) and press buttons. Skipped when Streamlit is not installed.
"""
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "..", "app.py")

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # pragma: no cover
    AppTest = None


@unittest.skipIf(AppTest is None, "streamlit not installed")
class TestApp(unittest.TestCase):
    def setUp(self):
        self.at = AppTest.from_file(APP, default_timeout=60).run()

    def test_loads_without_exception(self):
        self.assertFalse(self.at.exception, [e.value for e in self.at.exception])
        self.assertEqual(len(self.at.tabs), 5)

    def test_items_tab_shows_all_rows(self):
        texts = [m.value for m in self.at.markdown]
        self.assertTrue(any("95 of 95 items" in t for t in texts), texts[:5])

    def test_filter_narrows(self):
        self.at.text_input(key="items_filter").input("VPA").run()
        self.assertFalse(self.at.exception)
        texts = [m.value for m in self.at.markdown]
        self.assertTrue(any(t.endswith("of 95 items") and not t.startswith("95") for t in texts))

    def test_open_item_readme(self):
        self.at.text_input(key="items_filter").input("B95").run()
        self.at.selectbox(key="items_open").select("B95").run()
        self.assertFalse(self.at.exception)

    def test_tools_run_sample(self):
        self.at.selectbox(key="tool_name").select("VPA recommendation").run()
        self.at.button(key="tool_run").click().run()
        self.assertFalse(self.at.exception)
        self.assertTrue(any("cpu_target_milli" in c.value for c in self.at.code))
        self.assertTrue(any("exit code **0**" in m.value for m in self.at.markdown))

    def test_tools_paste_bad_input(self):
        self.at.selectbox(key="tool_name").select("Drain blockers (PDB)").run()
        self.at.radio(key="tool_src").set_value("Paste").run()
        self.at.text_area(key="tool_paste").input("not json").run()
        self.at.button(key="tool_run").click().run()
        self.assertFalse(self.at.exception)

    def test_unchecked_file_lines(self):
        self.assertFalse(self.at.exception)
        self.assertTrue(self.at.selectbox(key="unchecked_file").options)


if __name__ == "__main__":
    unittest.main()
