from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from nova_cli.models import Message, ProviderResponse, ToolSpec


class ProviderAdapter(ABC):
    @abstractmethod
    def complete(self, messages: List[Message], tools: List[ToolSpec]) -> ProviderResponse:
        raise NotImplementedError
