"""Regression tests for the kitchen-sink model and Zed Tree-sitter queries."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path


GRAMMAR = Path(__file__).resolve().parents[1]
ROOT = GRAMMAR.parent
FIXTURE = GRAMMAR / "test/fixtures/kitchen_sink.als"
LANGUAGE = ROOT / "languages/alloy"
TIMEOUT = 30


def tree_sitter(*args):
    if shutil.which("tree-sitter"):
        command = ["tree-sitter", *args]
    elif shutil.which("npm"):
        command = ["npm", "exec", "--offline", "--yes", "--package", "tree-sitter-cli@0.25.3", "--", "tree-sitter", *args]
    else:
        raise RuntimeError("Install Tree-sitter CLI 0.25.3, or npm with that CLI cached")
    result = subprocess.run(command, cwd=GRAMMAR, capture_output=True, text=True, timeout=TIMEOUT)
    if result.returncode:
        raise AssertionError(f"{' '.join(command)} failed ({result.returncode}):\n{result.stdout}\n{result.stderr}")
    return result.stdout


def query(name):
    output = tree_sitter("query", str(LANGUAGE / name), str(FIXTURE))
    matches = []
    current = None
    for line in output.splitlines():
        pattern = re.match(r"\s*pattern: (\d+)$", line)
        if pattern:
            current = {"pattern": int(pattern.group(1)), "captures": []}
            matches.append(current)
        capture = re.match(r"\s*capture: (?:\d+ - )?([^,]+), start: \((\d+), (\d+)\), end: \((\d+), (\d+)\)(?:, text: `(.*)`)?$", line)
        if capture and current is not None:
            current["captures"].append((capture.group(1), int(capture.group(2)), int(capture.group(3)), capture.group(6)))
    return matches


class KitchenSinkTest(unittest.TestCase):
    def test_model_parses_without_recovery(self):
        tree_sitter("parse", "--quiet", str(FIXTURE))

    def test_highlighting(self):
        captures = [capture for match in query("highlights.scm") for capture in match["captures"]]
        expected = {
            ("type", 3, 4, "Node"),
            ("type", 6, 4, 's"'),
            ("function", 8, 5, "connected"),
            ("label", 44, 0, "example"),
            ("keyword", 29, 2, "always"),
            ("operator", 29, 14, "'"),
        }
        self.assertTrue(expected.issubset(set(captures)), f"Missing captures: {expected - set(captures)}")
        self.assertFalse(any(name == "string" and line == 6 for name, line, _, _ in captures), "quoted identifier must not be highlighted as a string")

    def test_outline(self):
        names = {(line, text) for match in query("outline.scm") for name, line, _, text in match["captures"] if name == "name"}
        expected = {(3, "Node"), (6, 's"'), (8, "connected"), (34, "ReachabilityIncludesSelf"), (44, "example"), (47, "reachability")}
        self.assertTrue(expected.issubset(names), f"Missing outline names: {expected - names}")

    def test_runnable_captures_and_task_bindings(self):
        matches = query("runnables.scm")
        actual = []
        for match in matches:
            captures = match["captures"]
            runs = [c for c in captures if c[0] == "run"]
            names = [c[3] for c in captures if c[0] == "command_name"]
            self.assertEqual(len(runs), 1, match)
            actual.append((runs[0][1], names))
        self.assertEqual(actual, [(43, ["connected"]), (44, ["example"]), (45, ["temporalProperties"]), (46, []), (47, ["reachability"]), (48, ["NeighborsAreNodes"]), (49, [])])
        query_text = (LANGUAGE / "runnables.scm").read_text()
        tasks = json.loads((LANGUAGE / "tasks.json").read_text())
        tags = {tag for task in tasks for tag in task.get("tags", [])}
        self.assertTrue({"alloy-named-command", "alloy-anonymous-command"}.issubset(tags))
        self.assertIn('(#set! tag alloy-named-command)', query_text)
        self.assertIn('(#set! tag alloy-anonymous-command)', query_text)
        self.assertIn('$ZED_CUSTOM_command_name', json.dumps(tasks))


if __name__ == "__main__":
    unittest.main()
