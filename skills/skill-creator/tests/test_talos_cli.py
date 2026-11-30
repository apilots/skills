"""Behavioral coverage for the Talos CLI evaluation boundary."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.run_eval import run_eval, run_single_query, verify_explicit_loading
from scripts.run_loop import run_loop
from scripts.talos_cli import run_talos

FAKE_CLI = """#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys
import time

args = sys.argv[1:]
assert args[0] == "exec"
assert "--dangerously-skip-permissions" not in args
assert "--output-format" not in args
prompt = args[args.index("--") + 1]
config = json.loads(Path(os.environ["TALOS_CONFIG"]).read_text())
assert Path(os.environ["TALOS_HOME"]) != Path(os.environ["SOURCE_HOME"])
assert config["agent"]["kernel"]["plugins"]["sources"] == []
assert config["gateway"]["port"] > 0
if prompt == "timeout":
    time.sleep(20)
if prompt == "fail":
    print("controlled failure", file=sys.stderr)
    sys.exit(1)
if prompt == "waiting":
    print(json.dumps({"status": "waiting", "sessionId": "s", "turnId": "t"}))
    sys.exit(3)
blocks = []
roots = config["agent"]["kernel"]["plugins"]["roots"]
text = "answer"
if roots:
    skill_file = next(Path(roots[0]["path"]).glob("*/SKILL.md"))
    name = skill_file.parent.name
    if "loading verification token" in prompt:
        import re
        text = re.search(r"Loading verification token: ([a-f0-9]+)", skill_file.read_text()).group(1)
        if os.environ.get("BAD_LOADING"):
            text = "not loaded"
    else:
        query = json.loads(prompt.split("REQUEST_JSON:\\n", 1)[1])
        if query == "fail":
            print("controlled failure", file=sys.stderr)
            sys.exit(1)
        text = json.dumps({"skill": name if query in {"read", "later"} else None})
        if query == "malformed":
            text = name
blocks.append({"content": {"type": "assistantText", "data": {"phase": "finalAnswer", "text": text}}})
Path(args[args.index("--trajectory") + 1]).write_text("{}")
if prompt != "missing":
    Path(args[args.index("--transcript") + 1]).write_text(json.dumps(blocks))
print("intermediate progress")
print(json.dumps({"status": "completed", "sessionId": "s", "turnId": "t"}))
"""


class TalosCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.config = self.source / "talos.yaml"
        self.config.write_text(
            json.dumps({"llm": {"provider": "test", "model": "model"}})
        )
        binary = self.root / "talos"
        binary.write_text(FAKE_CLI)
        binary.chmod(0o755)
        self.environment = patch.dict(
            os.environ,
            {
                "PATH": str(self.root) + os.pathsep + os.environ["PATH"],
                "TALOS_HOME": str(self.source),
                "TALOS_CONFIG": str(self.config),
                "SOURCE_HOME": str(self.source),
            },
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_returns_only_canonical_final_answer(self):
        self.assertEqual(run_talos("answer", model="test:model").text, "answer")

    def test_detects_candidate_recommendation(self):
        self.assertTrue(
            run_single_query("read", "sample", "Sample task", 5, str(self.root))
        )

    def test_malformed_recommendation_is_an_error(self):
        with self.assertRaisesRegex(RuntimeError, "recommendation JSON"):
            run_single_query("malformed", "sample", "Sample task", 5, str(self.root))

    def test_null_recommendation_is_a_negative(self):
        self.assertFalse(
            run_single_query("mention", "sample", "Sample task", 5, str(self.root))
        )

    def test_cli_failure_is_not_scored_as_a_negative(self):
        with self.assertRaisesRegex(RuntimeError, "controlled failure"):
            run_talos("fail")

    def test_waiting_is_not_scored_as_completed(self):
        with self.assertRaisesRegex(RuntimeError, "waiting"):
            run_talos("waiting")

    def test_missing_export_fails_explicitly(self):
        with self.assertRaisesRegex(RuntimeError, "transcript"):
            run_talos("missing")

    def test_timeout_is_reported(self):
        with self.assertRaisesRegex(RuntimeError, "timed out"):
            run_talos("timeout", timeout=0.1)

    def test_shared_config_is_preserved(self):
        before = self.config.read_bytes()
        run_talos("answer")
        self.assertEqual(self.config.read_bytes(), before)

    def test_failed_negative_query_aborts_scoring(self):
        with self.assertRaisesRegex(RuntimeError, "controlled failure"):
            run_eval(
                [{"query": "fail", "should_trigger": False}],
                "sample",
                "Sample task",
                num_workers=1,
                timeout=5,
                project_root=self.root,
            )

    def test_native_loading_is_verified_separately(self):
        self.assertTrue(
            verify_explicit_loading("sample", "Sample task", 5, None)["verified"]
        )

    def test_failed_native_loading_aborts_scoring(self):
        with (
            patch.dict(os.environ, {"BAD_LOADING": "1"}),
            self.assertRaisesRegex(RuntimeError, "explicit loading"),
        ):
            run_eval(
                [{"query": "read", "should_trigger": True}],
                "sample",
                "Sample task",
                num_workers=1,
                timeout=5,
                project_root=self.root,
            )

    def test_report_separates_recommendation_and_loading(self):
        result = run_eval(
            [
                {"query": "read", "should_trigger": True},
                {"query": "mention", "should_trigger": False},
            ],
            "sample",
            "Sample task",
            num_workers=1,
            timeout=5,
            project_root=self.root,
        )
        self.assertEqual(
            (
                result["metric"],
                result["explicit_loading"]["verified"],
                result["summary"]["passed"],
            ),
            ("description_recommendation", True, 2),
        )

    def test_candidate_cannot_escape_the_isolated_root(self):
        with self.assertRaisesRegex(ValueError, "Candidate skill name"):
            run_talos("answer", candidate=("../../outside", "Invalid name"))

    def test_optimization_loop_preserves_metric_and_loading_evidence(self):
        skill = self.root / "sample"
        skill.mkdir()
        (skill / "SKILL.md").write_text(
            "---\nname: sample\ndescription: Sample tasks\n---\nInstructions\n"
        )
        result = run_loop(
            eval_set=[
                {"query": "read", "should_trigger": True},
                {"query": "mention", "should_trigger": False},
            ],
            skill_path=skill,
            description_override=None,
            num_workers=1,
            timeout=5,
            max_iterations=1,
            runs_per_query=1,
            trigger_threshold=0.5,
            holdout=0,
            model="test:model",
            verbose=False,
            live_report_path=self.root / "report.html",
        )
        self.assertEqual(
            (
                result["metric"],
                result["explicit_loading"]["verified"],
                result["best_score"],
            ),
            ("description_recommendation", True, "2/2"),
        )


if __name__ == "__main__":
    unittest.main()
