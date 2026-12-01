import unittest

from tools.check_readme import check

GOOD = """# 01. Node NotReady
Lab: kubeadm
Status: not run

## Scenario
x
## Solution
x
## Explanation
x
## Break it and redo
x
## Timed results
| Date | Attempt | Time | Notes |
## Cloud Foundation tie-back
x
"""


class CheckReadmeTest(unittest.TestCase):
    def test_good_readme_has_no_errors(self):
        self.assertEqual(check(GOOD), [])

    def test_missing_status_line(self):
        errors = check(GOOD.replace("Status: not run\n", ""))
        self.assertIn("missing Status line", errors)

    def test_bad_status_value(self):
        errors = check(GOOD.replace("Status: not run", "Status: done"))
        self.assertIn("Status must be 'not run' or 'run YYYY-MM-DD'", errors)

    def test_run_status_with_date_is_ok(self):
        self.assertEqual(check(GOOD.replace("not run", "run 2027-01-03")), [])

    def test_missing_section(self):
        errors = check(GOOD.replace("## Explanation\nx\n", ""))
        self.assertIn("missing section: Explanation", errors)

    def test_sections_out_of_order(self):
        swapped = GOOD.replace("## Scenario", "## TMP").replace("## Solution", "## Scenario").replace("## TMP", "## Solution")
        self.assertIn("sections out of order", check(swapped))

    def test_missing_lab_line(self):
        self.assertIn("missing Lab line", check(GOOD.replace("Lab: kubeadm\n", "")))

    def test_em_dash_rejected(self):
        self.assertIn("contains an em dash", check(GOOD + "a \u2014 b\n"))


if __name__ == "__main__":
    unittest.main()
