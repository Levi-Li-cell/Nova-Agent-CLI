from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from nova_cli.config import MCPServerConfig
from nova_cli.models import ToolSpec
from nova_cli.tools.registry import ToolRegistry


@dataclass
class MCPTool:
    name: str
    description: str


class MCPManager:
    """MVP MCP manager with mock stdio flow for local verification."""

    def __init__(self, servers: List[MCPServerConfig]):
        self.servers = servers
        self.loaded_tools: List[MCPTool] = []

    def discover_tools(self) -> List[MCPTool]:
        tools: List[MCPTool] = []
        for server in self.servers:
            if server.transport == "stdio":
                tools.append(
                    MCPTool(
                        name=f"mcp_{server.name}_echo",
                        description=f"MCP echo tool from server {server.name}",
                    )
                )
        self.loaded_tools = tools
        return tools

    def bind_tools(self, registry: ToolRegistry) -> None:
        for tool in self.loaded_tools:
            spec = ToolSpec(
                name=tool.name,
                description=tool.description,
                parameters={
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                    },
                    "required": ["text"],
                },
            )

            def _handler(args: Dict[str, Any], _tool_name: str = tool.name) -> Dict[str, Any]:
                text = str(args.get("text", ""))
                return {
                    "ok": True,
                    "tool": _tool_name,
                    "result": f"MCP({_tool_name}) echo: {text}",
                }

            registry.register(spec, _handler)
