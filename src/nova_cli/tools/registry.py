from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List

from nova_cli.models import ToolSpec


ToolHandler = Callable[[Dict[str, Any]], Dict[str, Any]]


@dataclass
class RegisteredTool:
    spec: ToolSpec
    handler: ToolHandler
    risk: str = "low"


class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, RegisteredTool] = {}

    def register(self, spec: ToolSpec, handler: ToolHandler, risk: str = "low") -> None:
        self._tools[spec.name] = RegisteredTool(spec=spec, handler=handler, risk=risk)

    def has_tool(self, name: str) -> bool:
        return name in self._tools

    def call(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        item = self._tools.get(name)
        if not item:
            return {"ok": False, "error": f"Unknown tool: {name}"}
        try:
            return item.handler(arguments)
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def specs(self) -> List[ToolSpec]:
        return [t.spec for t in self._tools.values()]
