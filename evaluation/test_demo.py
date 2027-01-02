import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import demo
from replay import classify


class DemoTests(unittest.TestCase):
    def run_demo(self, head):
        base = "cents=1999,v1=true"
        row = dict(base=base, head=head, expected=base, outcome=classify(base, head, base))
        output = io.StringIO()
        with patch.object(demo, "replay", return_value=row) as replay, \
                redirect_stdout(output), redirect_stderr(output):
            status = demo.main()
        replay.assert_called_once_with("08")
        return status, output.getvalue()

    def test_observed_change(self):
        status, output = self.run_demo("cents=1900,v1=false")
        self.assertEqual(status, 0)
        self.assertIn("cents=1900,v1=false", output)
        self.assertIn("observed regression", output)

    def test_inconclusive_run(self):
        status, output = self.run_demo(None)
        self.assertEqual(status, 2)
        self.assertIn("INCONCLUSIVE", output)
        self.assertNotIn("observed regression", output)

    def test_unexpected_observations(self):
        for head in ("cents=1999,v1=true", "cents=1999,v1=false"):
            self.assertEqual(self.run_demo(head)[0], 1)
