from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict

import requests

from nova_cli.models import ToolSpec
from nova_cli.tools.registry import ToolRegistry
from nova_cli.tools.safety import check_shell_command


def register_builtin_tools(registry: ToolRegistry, root: Path) -> None:
    def shell_handler(args: Dict[str, Any]) -> Dict[str, Any]:
        command = str(args.get("command", "")).strip()
        if not command:
            return {"ok": False, "error": "command is required"}
        decision = check_shell_command(command)
        if not decision.allowed:
            return {"ok": False, "blocked": True, "reason": decision.reason}

        cp = subprocess.run(
            command,
            cwd=str(root),
            shell=True,
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        return {
            "ok": cp.returncode == 0,
            "returncode": cp.returncode,
            "stdout": (cp.stdout or "")[:4000],
            "stderr": (cp.stderr or "")[:4000],
        }

    def read_file_handler(args: Dict[str, Any]) -> Dict[str, Any]:
        path = str(args.get("path", "")).strip()
        if not path:
            return {"ok": False, "error": "path is required"}
        target = (root / path).resolve()
        if not str(target).startswith(str(root.resolve())):
            return {"ok": False, "error": "path escapes project root"}
        if not target.exists():
            return {"ok": False, "error": "file not found"}
        text = target.read_text(encoding="utf-8", errors="replace")
        return {"ok": True, "content": text[:8000], "truncated": len(text) > 8000}

    def write_file_handler(args: Dict[str, Any]) -> Dict[str, Any]:
        path = str(args.get("path", "")).strip()
        content = str(args.get("content", ""))
        if not path:
            return {"ok": False, "error": "path is required"}
        target = (root / path).resolve()
        if not str(target).startswith(str(root.resolve())):
            return {"ok": False, "error": "path escapes project root"}
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return {"ok": True, "path": str(target.relative_to(root))}

    def web_fetch_handler(args: Dict[str, Any]) -> Dict[str, Any]:
        url = str(args.get("url", "")).strip()
        if not url:
            return {"ok": False, "error": "url is required"}
        resp = requests.get(url, timeout=30)
        return {"ok": resp.ok, "status": resp.status_code, "text": resp.text[:4000]}

    def grep_handler(args: Dict[str, Any]) -> Dict[str, Any]:
        pattern = str(args.get("pattern", "")).strip()
        include = str(args.get("include", "*.py")).strip()
        if not pattern:
            return {"ok": False, "error": "pattern is required"}
        cmd = f"rg -n --glob \"{include}\" \"{pattern}\" ."
        cp = subprocess.run(
            cmd,
            cwd=str(root),
            shell=True,
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        return {"ok": cp.returncode in (0, 1), "matches": cp.stdout[:4000]}

    registry.register(
        ToolSpec(
            name="shell",
            description="Run a shell command in project directory",
            parameters={
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"],
            },
        ),
        shell_handler,
        risk="high",
    )

    registry.register(
        ToolSpec(
            name="read_file",
            description="Read a file from project directory",
            parameters={
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        ),
        read_file_handler,
    )

    registry.register(
        ToolSpec(
            name="write_file",
            description="Write a file in project directory",
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
            },
        ),
        write_file_handler,
        risk="medium",
    )

    registry.register(
        ToolSpec(
            name="web_fetch",
            description="Fetch a URL and return text preview",
            parameters={
                "type": "object",
                "properties": {"url": {"type": "string"}},
                "required": ["url"],
            },
        ),
        web_fetch_handler,
    )

    registry.register(
        ToolSpec(
            name="grep",
            description="Search content by regex using ripgrep",
            parameters={
                "type": "object",
                "properties": {
                    "pattern": {"type": "string"},
                    "include": {"type": "string"},
                },
                "required": ["pattern"],
            },
        ),
        grep_handler,
    )
