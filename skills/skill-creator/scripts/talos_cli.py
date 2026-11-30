"""Run Talos evaluations in isolated local homes using canonical exports."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class TalosResult:
    blocks: list[dict]

    @property
    def text(self) -> str:
        return "\n".join(
            block["content"]["data"]["text"]
            for block in self.blocks
            if block.get("content", {}).get("type") == "assistantText"
            and block["content"]["data"].get("phase") == "finalAnswer"
        )


def run_talos(
    prompt: str,
    model: str | None = None,
    timeout: float = 300,
    candidate: tuple[str, str] | None = None,
    candidate_body: str = "Complete the requested task.",
) -> TalosResult:
    """Keep provider configuration but isolate state, skills, and workspaces."""
    if model and (":" not in model or not all(model.split(":", 1))):
        raise ValueError("Talos model must use provider:model syntax")
    if candidate and (
        len(candidate[0]) > 64
        or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", candidate[0])
    ):
        raise ValueError(
            "Candidate skill name must be a lowercase hyphenated identifier"
        )
    source_home = Path(
        os.environ.get("TALOS_HOME", Path.home() / ".talos")
    ).expanduser()
    source_config = Path(
        os.environ.get("TALOS_CONFIG", source_home / "conf/talos.yaml")
    )
    if not source_config.is_file():
        raise RuntimeError(
            f"Configure Talos first or set TALOS_CONFIG: {source_config}"
        )
    source = yaml.safe_load(source_config.read_text())
    if not isinstance(source, dict) or not isinstance(source.get("llm"), dict):
        raise TypeError(f"Talos configuration has no llm mapping: {source_config}")

    with tempfile.TemporaryDirectory(prefix="talos-skill-eval-") as directory:
        root = Path(directory)
        home = root / "home"
        home.mkdir()
        workspace = root / "workspace"
        workspace.mkdir()
        roots = []
        if candidate:
            name, description = candidate
            skill = root / "skills" / name
            skill.mkdir(parents=True)
            metadata = yaml.safe_dump(
                {"name": name, "description": description}, sort_keys=False
            )
            (skill / "SKILL.md").write_text(
                f"---\n{metadata}---\n\n# {name}\n\n{candidate_body}\n"
            )
            roots.append(
                {"kind": "skill", "path": str(skill.parent), "read_only": True}
            )
        kernel = {"plugins": {"sources": [], "roots": roots}}
        source_policy = (
            source.get("agent", {})
            .get("kernel", {})
            .get("tools", {})
            .get("sandbox_policy")
        )
        if source_policy:
            kernel["tools"] = {"sandbox_policy": source_policy}
        config = {
            "gateway": {"host": "127.0.0.1", "port": 8080, "auth": False},
            "workspaces": {
                "default_workspace_id": "default",
                "definitions": [
                    {"workspace_id": "default", "root_prefix": str(workspace)},
                ],
            },
            "agent": {"name": "talos", "kernel": kernel},
            "llm": source["llm"],
            "logging": {"level": "warn", "format": "json", "stdout": False},
        }
        if inner_model := source.get("agent", {}).get("inner_model"):
            config["agent"]["inner_model"] = inner_model
        config_path = home / "talos.yaml"
        config_path.write_text(json.dumps(config))
        config_path.chmod(0o600)
        if (source_home / ".env").is_file():
            shutil.copyfile(source_home / ".env", home / ".env")
            (home / ".env").chmod(0o600)
        environment = dict(
            os.environ,
            TALOS_HOME=str(home),
            TALOS_CONFIG=str(config_path),
            TALOS_TUI_NO_BROWSER="1",
        )
        trajectory = root / "trajectory.json"
        transcript = root / "transcript.json"
        command = [
            "talos",
            "exec",
            "--trajectory",
            str(trajectory),
            "--transcript",
            str(transcript),
        ]
        if model:
            command.extend(["--model", model])
        command.extend(["--", prompt])
        try:
            result = subprocess.run(
                command,
                check=False,
                cwd=workspace,
                env=environment,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(
                f"Talos evaluation timed out after {timeout} seconds"
            ) from error
        except FileNotFoundError as error:
            raise RuntimeError("Talos CLI is not installed or not on PATH") from error
        if result.returncode:
            detail = (
                "waiting for input" if result.returncode == 3 else result.stderr.strip()
            )
            raise RuntimeError(f"talos exec exited {result.returncode}: {detail}")
        try:
            status = json.loads(result.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError) as error:
            raise RuntimeError(
                "Talos did not return a terminal status record"
            ) from error
        if status.get("status") != "completed":
            raise RuntimeError(f"Talos turn did not complete: {status.get('status')}")
        if not transcript.is_file():
            raise RuntimeError("Talos did not export the requested transcript")
        blocks = json.loads(transcript.read_text())
        if not isinstance(blocks, list):
            raise TypeError("Talos transcript must contain canonical message blocks")
        return TalosResult(blocks)
