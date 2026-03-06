from __future__ import annotations

from typing import List

from nova_cli.models import Message, ProviderResponse, ToolCall, ToolSpec
from nova_cli.providers.base import ProviderAdapter


class MockProviderAdapter(ProviderAdapter):
    """Deterministic adapter for local testing without API keys."""

    def complete(self, messages: List[Message], tools: List[ToolSpec]) -> ProviderResponse:
        last_user = ""
        for m in reversed(messages):
            if m.role == "user":
                last_user = m.content
                break

        text = last_user.lower()
        if "tool `" in text and "result:" in text:
            return ProviderResponse(
                text="Tool execution received. Completed the request successfully.",
                tool_calls=[],
                usage={"input_tokens": 16, "output_tokens": 10, "latency_ms": 12},
            )

        if "list files" in text and any(t.name == "shell" for t in tools):
            return ProviderResponse(
                text="I will list files.",
                tool_calls=[ToolCall(name="shell", arguments={"command": "ls"})],
                usage={"input_tokens": 20, "output_tokens": 12, "latency_ms": 30},
            )

        if "readme" in text and any(t.name == "read_file" for t in tools):
            return ProviderResponse(
                text="I will read README.md.",
                tool_calls=[ToolCall(name="read_file", arguments={"path": "README.md"})],
                usage={"input_tokens": 25, "output_tokens": 14, "latency_ms": 35},
            )

        if "mcp" in text and any(t.name.startswith("mcp_") for t in tools):
            mcp_tool = next((t for t in tools if t.name.startswith("mcp_")), None)
            if mcp_tool:
                return ProviderResponse(
                    text="Calling MCP echo tool.",
                    tool_calls=[ToolCall(name=mcp_tool.name, arguments={"text": "hello from nova"})],
                    usage={"input_tokens": 18, "output_tokens": 9, "latency_ms": 20},
                )

        return ProviderResponse(
            text=(
                "Nova mock provider response: no tool call required. "
                "Ask me to 'list files', 'readme', or 'mcp'."
            ),
            usage={"input_tokens": 15, "output_tokens": 18, "latency_ms": 15},
        )
