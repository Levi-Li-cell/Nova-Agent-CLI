from pathlib import Path

from nova_cli.config import load_config


def test_load_example_config() -> None:
    cfg = load_config(Path("nova.config.example.toml"))
    assert cfg.project_name == "nova-agent-cli"
    assert cfg.default_profile == "openai_default"
    assert "mock_default" in cfg.profiles
    assert len(cfg.mcp_servers) >= 1


def test_load_default_config_with_mock_profile() -> None:
    cfg = load_config(Path("nova.config.toml"))
    profile = cfg.resolve_profile()
    assert profile.provider == "mock"
