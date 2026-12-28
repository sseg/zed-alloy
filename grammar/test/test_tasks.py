#!/usr/bin/env python3
"""Exercise the named Zed task against the installed Alloy CLI."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "grammar/test/fixtures/kitchen_sink.als"


class NamedTaskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("alloy"):
            raise unittest.SkipTest("Alloy CLI not available on PATH")
        tasks = json.loads((ROOT / "languages/alloy/tasks.json").read_text())
        cls.command = next(task["command"] for task in tasks if "alloy-named-command" in task.get("tags", []))

    def run_task(self, selector):
        with tempfile.TemporaryDirectory() as temporary:
            env = dict(os.environ, ALLOY_MODEL=str(MODEL), ALLOY_COMMAND=selector, TMPDIR=temporary)
            return subprocess.run(
                ["sh", "-c", self.command], cwd=MODEL.parent, env=env,
                text=True, capture_output=True, timeout=60,
            )

    def test_matching_selector_runs(self):
        result = self.run_task("connected")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("SAT", result.stdout + result.stderr)

    def test_unmatched_selector_fails(self):
        result = self.run_task("no_such_alloy_command")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("produced no receipt", result.stderr)

    def test_empty_selector_fails(self):
        result = self.run_task("")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing Alloy command selector", result.stderr)


if __name__ == "__main__":
    unittest.main()
