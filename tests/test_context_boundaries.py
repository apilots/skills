"""Guard the catalog's runtime instructions and distribution-only attribution."""

import contextlib
import importlib
import io
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/skill-creator"))
package_skill = importlib.import_module("scripts.package_skill").package_skill

UPSTREAM = {
    "algorithmic-art": "anthropics/skills",
    "brand-guidelines": "anthropics/skills",
    "canvas-design": "anthropics/skills",
    "deep-research": "google-gemini/demolab",
    "frontend-design": "anthropics/skills",
    "gemini-frontend-design": "google-gemini/demolab",
    "internal-comms": "anthropics/skills",
    "mcp-builder": "anthropics/skills",
    "skill-creator": "anthropics/skills",
    "slack-gif-creator": "anthropics/skills",
    "theme-factory": "anthropics/skills",
    "web-artifacts-builder": "anthropics/skills",
    "webapp-testing": "anthropics/skills",
}
FOREIGN_HOST = re.compile(
    r"\b(?:claude|anthropic|anthropics|cowork)\b|\.claude/|/mnt/(?:data|user-data)(?:/|\b)",
    re.IGNORECASE,
)
TEXT_SUFFIXES = {".md", ".py", ".sh", ".js", ".ts", ".html", ".yaml", ".yml", ".json"}


class ContextBoundaryTests(unittest.TestCase):
    def test_runtime_surfaces_do_not_contain_foreign_host_content(self):
        violations = []
        for directory in (ROOT / "skills", ROOT / "template"):
            for path in directory.rglob("*"):
                if path.suffix not in TEXT_SUFFIXES or path.name == "NOTICE.md":
                    continue
                if "__pycache__" in path.parts:
                    continue
                match = FOREIGN_HOST.search(path.read_text())
                if match:
                    violations.append(f"{path.relative_to(ROOT)}: {match.group()}")
        self.assertEqual(violations, [])

    def test_imported_skills_retain_attribution_and_immutable_sources(self):
        for name, repository in UPSTREAM.items():
            with self.subTest(skill=name):
                notice = (ROOT / "skills" / name / "NOTICE.md").read_text()
                self.assertIn(repository, notice)
                self.assertRegex(notice, r"[a-f0-9]{40}")

    def test_skill_archives_retain_notices_and_original_license(self):
        with tempfile.TemporaryDirectory() as directory:
            for name in UPSTREAM:
                with (
                    self.subTest(skill=name),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    source = ROOT / "skills" / name
                    archive_path = package_skill(source, directory)
                    self.assertIsNotNone(archive_path)
                    with zipfile.ZipFile(archive_path) as archive:
                        self.assertEqual(
                            archive.read(f"{name}/NOTICE.md"),
                            (source / "NOTICE.md").read_bytes(),
                        )
                        self.assertEqual(
                            archive.read(f"{name}/LICENSE.txt"),
                            (source / "LICENSE.txt").read_bytes(),
                        )


if __name__ == "__main__":
    unittest.main()
