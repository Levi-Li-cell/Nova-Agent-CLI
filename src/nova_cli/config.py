from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore


@dataclass
class ProviderProfile:
    name: str
    provider: str
    model: str
    api_key_env: str = ""
    base_url: str = ""
    temperature: float = 0.2


@dataclass
class MCPServerConfig:
    name: str
    transport: str
    command: str = ""
    args: List[str] = field(default_factory=list)
    url: str = ""


@dataclass
class SkillsConfig:
    directory: str = "./skills"
    auto_match: bool = True


@dataclass
class RuntimeConfig:
    working_directory: str = "."
    stream: bool = True
    max_turns: int = 20


@dataclass
class AppConfig:
    project_name: str = "nova-agent-cli"
    default_profile: str = "mock_default"
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
    profiles: Dict[str, ProviderProfile] = field(default_factory=dict)
    mcp_servers: List[MCPServerConfig] = field(default_factory=list)
    skills: SkillsConfig = field(default_factory=SkillsConfig)

    def resolve_profile(self, name: Optional[str] = None) -> ProviderProfile:
        key = name or self.default_profile
        profile = self.profiles.get(key)
        if not profile:
            raise ValueError(f"Unknown provider profile: {key}")
        return profile


def _to_profile(name: str, data: Dict[str, Any]) -> ProviderProfile:
    return ProviderProfile(
        name=name,
        provider=str(data.get("provider", "mock")),
        model=str(data.get("model", "mock-model")),
        api_key_env=str(data.get("api_key_env", "")),
        base_url=str(data.get("base_url", "")),
        temperature=float(data.get("temperature", 0.2)),
    )


def _to_mcp_server(data: Dict[str, Any]) -> MCPServerConfig:
    return MCPServerConfig(
        name=str(data.get("name", "mcp")),
        transport=str(data.get("transport", "stdio")),
        command=str(data.get("command", "")),
        args=[str(x) for x in data.get("args", [])],
        url=str(data.get("url", "")),
    )


def load_config(config_path: Optional[Path] = None) -> AppConfig:
    path = config_path or Path("nova.config.toml")
    if not path.exists():
        # fallback to example with mock-safe defaults
        example = Path("nova.config.example.toml")
        if example.exists():
            path = example
        else:
            return AppConfig(
                profiles={
                    "mock_default": ProviderProfile(
                        name="mock_default",
                        provider="mock",
                        model="mock-model",
                    )
                }
            )

    data = tomllib.loads(path.read_text(encoding="utf-8"))

    project = data.get("project", {}) if isinstance(data, dict) else {}
    runtime_data = data.get("runtime", {}) if isinstance(data, dict) else {}
    provider = data.get("provider", {}) if isinstance(data, dict) else {}

    default_profile = str(provider.get("default_profile", "mock_default"))
    profiles_data = provider.get("profiles", {}) if isinstance(provider, dict) else {}

    profiles: Dict[str, ProviderProfile] = {}
    if isinstance(profiles_data, dict):
        for name, item in profiles_data.items():
            if isinstance(item, dict):
                profiles[name] = _to_profile(name, item)

    if "mock_default" not in profiles:
        profiles["mock_default"] = ProviderProfile(
            name="mock_default",
            provider="mock",
            model="mock-model",
        )

    mcp_servers_raw = data.get("mcp", {}).get("servers", []) if isinstance(data, dict) else []
    mcp_servers = [_to_mcp_server(x) for x in mcp_servers_raw if isinstance(x, dict)]

    skills_raw = data.get("skills", {}) if isinstance(data, dict) else {}
    skills = SkillsConfig(
        directory=str(skills_raw.get("directory", "./skills")),
        auto_match=bool(skills_raw.get("auto_match", True)),
    )

    runtime = RuntimeConfig(
        working_directory=str(runtime_data.get("working_directory", ".")),
        stream=bool(runtime_data.get("stream", True)),
        max_turns=int(runtime_data.get("max_turns", 20)),
    )

    cfg = AppConfig(
        project_name=str(project.get("name", "nova-agent-cli")),
        default_profile=default_profile,
        runtime=runtime,
        profiles=profiles,
        mcp_servers=mcp_servers,
        skills=skills,
    )

    # env override for default profile
    env_profile = os.getenv("NOVA_PROFILE")
    if env_profile:
        cfg.default_profile = env_profile

    return cfg
