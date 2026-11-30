"""Capture actual Talos model requests using a credential-free loopback provider."""

from __future__ import annotations

import html
import json
import os
import re
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = re.compile(r"\b(?:claude|anthropic|anthropics|cowork)\b", re.IGNORECASE)
MODEL = "context-fixture"


class ContextFixture(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if not body.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "model": MODEL,
                        "choices": [
                            {
                                "message": {
                                    "role": "assistant",
                                    "content": "Context check",
                                },
                                "finish_reason": "stop",
                            }
                        ],
                    }
                ).encode()
            )
            return

        messages = body["messages"]
        system = "\n".join(
            message["content"] for message in messages if message["role"] == "system"
        )
        decoded_system = html.unescape(system)
        user = next(
            message["content"]
            for message in reversed(messages)
            if message["role"] == "user"
        )
        match = re.search(r"CONTEXT_CASE=([a-z0-9-]+)", user)
        case = match.group(1) if match else "unknown"
        failures = self.server.failures
        if forbidden := FORBIDDEN.search(json.dumps(body)):
            failures.append(f"{case}: forbidden host content: {forbidden.group()}")
        if "# Upstream Attribution" in decoded_system:
            failures.append(f"{case}: distribution notice entered the system context")
        for name, contents in self.server.skills.items():
            loaded = contents.strip() in decoded_system
            if loaded != (case == name):
                failures.append(
                    f"{case}: unexpected full-instruction loading state for {name}: {loaded}"
                )
        for contents in self.server.licenses:
            if contents.strip() in decoded_system:
                failures.append(
                    f"{case}: a full license text entered the system context"
                )
        self.server.seen.add(case)

        chunks = [
            {
                "id": "context-check",
                "model": MODEL,
                "object": "chat.completion.chunk",
                "choices": [
                    {
                        "index": 0,
                        "delta": {"role": "assistant", "content": "CONTEXT_OK"},
                        "finish_reason": None,
                    }
                ],
            },
            {
                "id": "context-check",
                "model": MODEL,
                "object": "chat.completion.chunk",
                "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
            },
        ]
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(
            (
                "".join(f"data: {json.dumps(chunk)}\n\n" for chunk in chunks)
                + "data: [DONE]\n\n"
            ).encode()
        )


def main():
    skills = {
        path.parent.name: path.read_text()
        for path in sorted((ROOT / "skills").glob("*/SKILL.md"))
    }
    if not skills:
        raise RuntimeError("No catalog skills found")
    with (
        tempfile.TemporaryDirectory(prefix="talos-context-check-") as directory,
        ThreadingHTTPServer(("127.0.0.1", 0), ContextFixture) as server,
    ):
        home = Path(directory)
        server.skills = skills
        server.licenses = {
            path.read_text() for path in (ROOT / "skills").glob("*/LICENSE.txt")
        }
        server.failures = []
        server.seen = set()
        config = home / "config.json"
        config.write_text(
            json.dumps(
                {
                    "gateway": {"host": "127.0.0.1", "port": 8080, "auth": False},
                    "workspaces": {
                        "default_workspace_id": "default",
                        "definitions": [
                            {"workspace_id": "default", "root_prefix": "workspace"},
                        ],
                    },
                    "agent": {
                        "name": "talos",
                        "kernel": {
                            "plugins": {
                                "sources": [],
                                "roots": [
                                    {
                                        "kind": "skill",
                                        "path": str(ROOT / "skills"),
                                        "read_only": True,
                                    }
                                ],
                            }
                        },
                    },
                    "llm": {
                        "provider": "context-fixture",
                        "model": MODEL,
                        "custom_providers": {
                            "context-fixture": {
                                "name": "Local context fixture",
                                "protocol": "chat",
                                "api_key": "loopback-fixture-only",
                                "base_url": f"http://127.0.0.1:{server.server_port}/v1",
                                "models": [
                                    {
                                        "id": MODEL,
                                        "name": "Context fixture",
                                        "context_window": 131072,
                                        "input": ["text"],
                                        "cost": {
                                            "input": 0,
                                            "output": 0,
                                            "cache_read": 0,
                                            "cache_write": 0,
                                        },
                                    }
                                ],
                            },
                        },
                    },
                    "logging": {"level": "error", "format": "json", "stdout": False},
                }
            )
        )
        environment = dict(
            os.environ,
            TALOS_HOME=str(home),
            TALOS_CONFIG=str(config),
            TALOS_TUI_NO_BROWSER="1",
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for case in ("discovery", *skills):
                selection = f"Use ${case}. " if case != "discovery" else ""
                prompt = f"{selection}Do not perform a task or use tools. Reply CONTEXT_OK.\nCONTEXT_CASE={case}"
                result = subprocess.run(
                    [
                        "talos",
                        "exec",
                        "--model",
                        f"context-fixture:{MODEL}",
                        "--",
                        prompt,
                    ],
                    cwd=home,
                    env=environment,
                    capture_output=True,
                    text=True,
                    timeout=45,
                    check=False,
                )
                if result.returncode:
                    raise RuntimeError(
                        f"{case}: talos exec exited {result.returncode}: {result.stderr.strip()}"
                    )
                status = json.loads(result.stdout.strip().splitlines()[-1])
                if status.get("status") != "completed":
                    raise RuntimeError(f"{case}: incomplete Talos Turn")
                if server.failures:
                    raise RuntimeError("\n".join(server.failures))
                print(f"Context boundary: {case}: PASS", flush=True)
            if server.seen != {"discovery", *skills}:
                raise RuntimeError(
                    "Not every context case reached the loopback provider"
                )
        finally:
            server.shutdown()
    print(
        f"Verified discovery and {len(skills)} explicit skill contexts; temporary runtime removed"
    )


if __name__ == "__main__":
    main()
