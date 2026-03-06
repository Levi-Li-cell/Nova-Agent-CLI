from pathlib import Path

from nova_cli.core.agent_loop import AgentLoop
from nova_cli.models import Message
from nova_cli.observability.events import EventLogger
from nova_cli.providers.mock import MockProviderAdapter
from nova_cli.tools.builtin import register_builtin_tools
from nova_cli.tools.registry import ToolRegistry


def test_agent_loop_runs_with_mock_and_tools(tmp_path: Path) -> None:
    registry = ToolRegistry()
    register_builtin_tools(registry, tmp_path)

    logger = EventLogger(tmp_path / "events.jsonl")
    loop = AgentLoop(
        provider=MockProviderAdapter(),
        registry=registry,
        event_logger=logger,
        max_turns=4,
    )

    result = loop.run([Message(role="user", content="list files")])
    assert result.turns >= 1
    assert "Completed" in result.final_text
    assert (tmp_path / "events.jsonl").exists()
