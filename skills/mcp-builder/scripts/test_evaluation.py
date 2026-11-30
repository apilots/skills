"""Test observable Talos MCP evaluator results and failure handling."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evaluation import evaluate_question, parse_evaluation_file


class EvaluationTests(unittest.TestCase):
    def transcript_result(self, command, **kwargs):
        self.assertEqual(command[:2], ["talos", "exec"])
        path = Path(command[command.index("--transcript") + 1])
        blocks = [
            {"content": {"type": "toolCall", "data": {"name": "mcp_lookup"}}},
            {
                "content": {
                    "type": "assistantText",
                    "data": {
                        "phase": "commentary",
                        "text": "<response>wrong</response>",
                    },
                }
            },
            {
                "content": {
                    "type": "assistantText",
                    "data": {"phase": "finalAnswer", "text": "<response>42</response>"},
                }
            },
        ]
        path.write_text(json.dumps(blocks))
        return subprocess.CompletedProcess(
            command, 0, 'progress\n{"status":"completed"}\n', ""
        )

    def test_reads_canonical_final_answer_and_observed_tool_calls(self):
        with patch("evaluation.subprocess.run", side_effect=self.transcript_result):
            result = evaluate_question("Question", "provider:model", 5)
        self.assertEqual(
            (result["actual"], result["tool_calls"]), ("42", ["mcp_lookup"])
        )

    def test_waiting_cannot_be_scored_as_a_completed_answer(self):
        with (
            patch(
                "evaluation.subprocess.run",
                return_value=subprocess.CompletedProcess([], 3, "waiting", ""),
            ),
            self.assertRaisesRegex(RuntimeError, "exited 3"),
        ):
            evaluate_question("Question", None, 5)

    def test_timeout_is_explicit(self):
        with (
            patch(
                "evaluation.subprocess.run",
                side_effect=subprocess.TimeoutExpired("talos", 5),
            ),
            self.assertRaisesRegex(RuntimeError, "timed out"),
        ):
            evaluate_question("Question", None, 5)

    def test_empty_evaluation_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "eval.xml"
            path.write_text("<evaluation/>")
            with self.assertRaisesRegex(ValueError, "No evaluation pairs"):
                parse_evaluation_file(path)


if __name__ == "__main__":
    unittest.main()
