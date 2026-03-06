from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PolicyDecision:
    allowed: bool
    reason: str = ""
    risk: str = "low"


FORBIDDEN_PATTERNS = [
    "rm -rf /",
    "shutdown",
    "reboot",
    "format ",
    "mkfs",
    "diskpart",
]


def check_shell_command(command: str) -> PolicyDecision:
    cmd = command.lower().strip()
    for pattern in FORBIDDEN_PATTERNS:
        if pattern in cmd:
            return PolicyDecision(allowed=False, reason=f"blocked dangerous pattern: {pattern}", risk="high")

    if "rm -rf" in cmd:
        return PolicyDecision(allowed=False, reason="blocked recursive delete", risk="high")
    if cmd.startswith("git reset --hard"):
        return PolicyDecision(allowed=False, reason="blocked hard reset", risk="high")

    return PolicyDecision(allowed=True, reason="allowed", risk="low")
