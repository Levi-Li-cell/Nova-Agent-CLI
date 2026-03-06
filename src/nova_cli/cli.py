from __future__ import annotations

from pathlib import Path
from typing import Optional
import subprocess

import typer
from rich.console import Console
from rich.panel import Panel

from nova_cli.config import load_config
from nova_cli.core.agent_loop import AgentLoop
from nova_cli.mcp.manager import MCPManager
from nova_cli.models import Message
from nova_cli.observability.events import EventLogger
from nova_cli.providers.factory import create_provider
from nova_cli.session.store import SessionStore
from nova_cli.skills.loader import load_skills, match_skills
from nova_cli.tools.builtin import register_builtin_tools
from nova_cli.tools.registry import ToolRegistry


app = typer.Typer(help="Nova Agent CLI")
console = Console()


def _runtime_dir(root: Path) -> Path:
    return root / ".nova" / "runtime"


def _build_runtime(config_path: Optional[str], profile: Optional[str]):
    cfg = load_config(Path(config_path) if config_path else None)
    selected_profile = cfg.resolve_profile(profile)
    provider = create_provider(selected_profile)

    root = Path(cfg.runtime.working_directory).resolve()
    runtime_dir = _runtime_dir(root)
    runtime_dir.mkdir(parents=True, exist_ok=True)

    registry = ToolRegistry()
    register_builtin_tools(registry, root)

    mcp_manager = MCPManager(cfg.mcp_servers)
    mcp_tools = mcp_manager.discover_tools()
    mcp_manager.bind_tools(registry)

    skills_dir = Path(cfg.skills.directory)
    if not skills_dir.is_absolute():
        skills_dir = root / skills_dir
    skills = load_skills(skills_dir)

    events = EventLogger(runtime_dir / "events.jsonl")
    sessions = SessionStore(runtime_dir / "sessions")
    return cfg, root, provider, registry, events, sessions, skills, mcp_tools


@app.command()
def doctor(config: Optional[str] = typer.Option(None, help="Path to nova config file")) -> None:
    """Show environment readiness summary."""
    cfg, root, provider, registry, _events, _sessions, skills, mcp_tools = _build_runtime(config, None)
    console.print("[green]Nova Agent CLI doctor:[/green]")
    console.print(f"- project: {cfg.project_name}")
    console.print(f"- root: {root}")
    console.print(f"- default profile: {cfg.default_profile}")
    console.print(f"- tools: {len(registry.specs())}")
    console.print(f"- mcp tools: {len(mcp_tools)}")
    console.print(f"- skills: {len(skills)}")


@app.command()
def plan() -> None:
    """Print design artifacts generated in this phase."""
    console.print("- REQUIREMENTS.md")
    console.print("- SOLUTION_ARCHITECTURE.md")
    console.print("- TASK_BACKLOG.md")


@app.command()
def mcp(config: Optional[str] = typer.Option(None, help="Path to nova config file")) -> None:
    """List discovered MCP tools."""
    _cfg, _root, _provider, _registry, _events, _sessions, _skills, mcp_tools = _build_runtime(config, None)
    if not mcp_tools:
        console.print("No MCP tools discovered.")
        return
    console.print("Discovered MCP tools:")
    for tool in mcp_tools:
        console.print(f"- {tool.name}: {tool.description}")


@app.command()
def skills(
    text: str = typer.Option("", help="Optional text to match skills against"),
    config: Optional[str] = typer.Option(None, help="Path to nova config file"),
) -> None:
    """List skills and optional trigger matches."""
    _cfg, _root, _provider, _registry, _events, _sessions, loaded_skills, _mcp_tools = _build_runtime(config, None)
    if not loaded_skills:
        console.print("No skills loaded.")
        return

    console.print("Loaded skills:")
    for sk in loaded_skills:
        console.print(f"- {sk.name}: {sk.description}")

    if text:
        matched = match_skills(text, loaded_skills)
        console.print(f"\nMatches for: {text}")
        if not matched:
            console.print("- (none)")
        for sk in matched:
            console.print(f"- {sk.name}")


@app.command()
def chat(
    prompt: str = typer.Argument(..., help="User prompt"),
    profile: Optional[str] = typer.Option(None, help="Provider profile name"),
    config: Optional[str] = typer.Option(None, help="Path to nova config file"),
) -> None:
    """Run one-shot chat with tool loop, skills, and MCP tools."""
    cfg, root, provider, registry, events, sessions, loaded_skills, _mcp_tools = _build_runtime(config, profile)

    session_id = sessions.create_session(title="chat")
    messages = [Message(role="user", content=prompt)]
    sessions.append_message(session_id, messages[0])

    matched_skills = match_skills(prompt, loaded_skills) if cfg.skills.auto_match else []
    loop = AgentLoop(provider=provider, registry=registry, event_logger=events, max_turns=cfg.runtime.max_turns)
    result = loop.run(messages=messages, skills=matched_skills)

    sessions.append_message(session_id, Message(role="assistant", content=result.final_text))
    console.print(Panel(result.final_text, title="Nova Response", border_style="green"))
    console.print(f"session_id={session_id} turns={result.turns} latency_ms={result.total_latency_ms:.2f}")


@app.command("sessions")
def list_sessions(config: Optional[str] = typer.Option(None, help="Path to nova config file")) -> None:
    """List persisted chat sessions."""
    _cfg, _root, _provider, _registry, _events, sessions, _loaded_skills, _mcp_tools = _build_runtime(config, None)
    rows = sessions.list_sessions()
    if not rows:
        console.print("No sessions found.")
        return
    console.print("Sessions:")
    for row in rows[:20]:
        console.print(
            f"- {row['session_id']} | {row['title']} | messages={row['message_count']} | {row['updated_at']}"
        )


@app.command()
def gitcheck(config: Optional[str] = typer.Option(None, help="Path to nova config file")) -> None:
    """Show git status and diff summary for project workflow checks."""
    _cfg, root, _provider, _registry, _events, _sessions, _loaded_skills, _mcp_tools = _build_runtime(config, None)
    cp_status = subprocess.run(
        ["git", "status", "--short"],
        cwd=str(root),
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    cp_diff = subprocess.run(
        ["git", "diff", "--stat"],
        cwd=str(root),
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )

    console.print("Git status --short:")
    console.print(cp_status.stdout.strip() or "(clean)")
    console.print("\nGit diff --stat:")
    console.print(cp_diff.stdout.strip() or "(no diff)")


if __name__ == "__main__":
    app()
