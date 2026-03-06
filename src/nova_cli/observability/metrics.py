from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Metrics:
    input_tokens: int = 0
    output_tokens: int = 0
    total_cost: float = 0.0
    total_latency_ms: float = 0.0

    def add_usage(self, usage: dict) -> None:
        self.input_tokens += int(usage.get("input_tokens", 0))
        self.output_tokens += int(usage.get("output_tokens", 0))
        self.total_latency_ms += float(usage.get("latency_ms", 0))

    def add_cost(self, price_per_1k_input: float = 0.0, price_per_1k_output: float = 0.0) -> None:
        self.total_cost = (
            (self.input_tokens / 1000.0) * float(price_per_1k_input)
            + (self.output_tokens / 1000.0) * float(price_per_1k_output)
        )
