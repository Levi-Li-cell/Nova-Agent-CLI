from __future__ import annotations

import os
from typing import Dict, List

import requests

from nova_cli.models import Message, ProviderResponse, ToolCall, ToolSpec
from nova_cli.providers.base import ProviderAdapter


class OpenAICompatibleAdapter(ProviderAdapter):
    def __init__(
        self,
        model: str,
        api_key_env: str = "OPENAI_API_KEY",
        base_url: str = "https://api.openai.com/v1",
        temperature: float = 0.2,
    ):
        self.model = model
        self.api_key_env = api_key_env
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature

    def _headers(self) -> Dict[str, str]:
        key = os.getenv(self.api_key_env, "")
        if not key and "localhost" not in self.base_url:
            raise RuntimeError(f"Missing API key in env var: {self.api_key_env}")
        headers = {"Content-Type": "application/json"}
        if key:
            headers["Authorization"] = f"Bearer {key}"
        return headers

    def complete(self, messages: List[Message], tools: List[ToolSpec]) -> ProviderResponse:
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": self.temperature,
        }

        if tools:
            payload["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters or {"type": "object", "properties": {}},
                    },
                }
                for t in tools
            ]
            payload["tool_choice"] = "auto"

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers=self._headers(),
            json=payload,
            timeout=90,
        )
        resp.raise_for_status()
        data = resp.json()
        choice = (data.get("choices") or [{}])[0]
        message = choice.get("message", {})
        content = message.get("content") or ""

        tool_calls: List[ToolCall] = []
        for tc in message.get("tool_calls", []) or []:
            function = tc.get("function", {})
            name = function.get("name", "")
            arguments = function.get("arguments", "{}")
            if isinstance(arguments, str):
                import json

                try:
                    parsed = json.loads(arguments)
                except Exception:
                    parsed = {"raw": arguments}
            elif isinstance(arguments, dict):
                parsed = arguments
            else:
                parsed = {}
            tool_calls.append(ToolCall(name=name, arguments=parsed))

        usage = data.get("usage", {})
        return ProviderResponse(
            text=content,
            tool_calls=tool_calls,
            usage={
                "input_tokens": usage.get("prompt_tokens", 0),
                "output_tokens": usage.get("completion_tokens", 0),
                "latency_ms": 0,
            },
        )
