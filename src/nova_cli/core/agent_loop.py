from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

from nova_cli.models import ChatResult, Message, SessionEvent
from nova_cli.observability.events import EventLogger
from nova_cli.observability.metrics import Metrics
from nova_cli.providers.base import ProviderAdapter
from nova_cli.skills.loader import Skill
from nova_cli.tools.registry import ToolRegistry


class AgentLoop:
    def __init__(
        self,
        provider: ProviderAdapter,
        registry: ToolRegistry,
        event_logger: EventLogger,
        max_turns: int = 20,
    ):
        self.provider = provider
        self.registry = registry
        self.event_logger = event_logger
        self.max_turns = max(1, int(max_turns))

    def run(self, messages: List[Message], skills: Optional[List[Skill]] = None) -> ChatResult:
        events: List[SessionEvent] = []
        metrics = Metrics()

        if skills:
            for skill in skills:
                instruction = (
                    f"[Skill:{skill.name}] {skill.description}\n"
                    f"Instructions:\n{skill.body[:2000]}"
                )
                messages.append(Message(role="system", content=instruction))

        for turn in range(1, self.max_turns + 1):
            self.event_logger.log("model_call", {"turn": turn, "message_count": len(messages)})
            response = self.provider.complete(messages=messages, tools=self.registry.specs())
            metrics.add_usage(response.usage)
            self.event_logger.log(
                "model_response",
                {
                    "turn": turn,
                    "text": response.text[:500],
                    "tool_calls": [tc.name for tc in response.tool_calls],
                    "usage": response.usage,
                },
            )

            if response.text:
                messages.append(Message(role="assistant", content=response.text))

            if not response.tool_calls:
                metrics.add_cost(price_per_1k_input=0.0, price_per_1k_output=0.0)
                return ChatResult(
                    final_text=response.text,
                    turns=turn,
                    events=events,
                    total_cost=metrics.total_cost,
                    total_latency_ms=metrics.total_latency_ms,
                )

            for tool_call in response.tool_calls:
                self.event_logger.log(
                    "tool_call",
                    {"turn": turn, "tool_name": tool_call.name, "arguments": tool_call.arguments},
                )
                result = self.registry.call(tool_call.name, tool_call.arguments)
                self.event_logger.log(
                    "tool_result",
                    {"turn": turn, "tool_name": tool_call.name, "result": result},
                )
                result_text = json.dumps(result, ensure_ascii=True)
                messages.append(
                    Message(
                        role="user",
                        content=f"Tool `{tool_call.name}` result: {result_text}",
                    )
                )

        return ChatResult(
            final_text="Loop ended due to max turns.",
            turns=self.max_turns,
            events=events,
            total_cost=metrics.total_cost,
            total_latency_ms=metrics.total_latency_ms,
            error="max_turns_reached",
        )
