from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Message:
    role: str
    content: str


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolCall:
    name: str
    arguments: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProviderResponse:
    text: str = ""
    tool_calls: List[ToolCall] = field(default_factory=list)
    usage: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SessionEvent:
    event_type: str
    payload: Dict[str, Any]


@dataclass
class ChatResult:
    final_text: str
    turns: int
    events: List[SessionEvent] = field(default_factory=list)
    total_cost: float = 0.0
    total_latency_ms: float = 0.0
    error: Optional[str] = None
