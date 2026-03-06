# Nova Agent CLI

A Claude-like command-line AI agent development tool.

This project targets:
- Multi-model support (OpenAI/Anthropic/Gemini/OpenRouter/Ollama)
- API key and provider profile management
- MCP server integration for external tools
- Skills loading and execution workflows
- Project-oriented coding agent loops with tool use and safety controls

Current status:
- Design phase initialized
- Requirements, architecture, and task backlog defined
- MVP implementation completed (agent loop, provider adapters, tools, MCP discovery/proxy, skills, sessions, observability)

## Quickstart

```bash
python -m pip install -e ".[dev]"
python -m nova_cli.cli doctor --config "nova.config.toml"
python -m nova_cli.cli mcp --config "nova.config.toml"
python -m nova_cli.cli chat "please use mcp" --config "nova.config.toml"
python verify_nova_mvp.py
```

## Key Commands

- `python -m nova_cli.cli doctor --config "nova.config.toml"`
- `python -m nova_cli.cli mcp --config "nova.config.toml"`
- `python -m nova_cli.cli skills --config "nova.config.toml"`
- `python -m nova_cli.cli chat "list files" --config "nova.config.toml"`
- `python -m nova_cli.cli sessions --config "nova.config.toml"`

## Notes

- For local development and CI simulation, default profile in `nova.config.toml` is `mock_default`.
- Additional provider profiles are included for OpenAI/Anthropic/Gemini/OpenRouter/Ollama.
- MCP path is verified via discovered mock stdio tool proxy (`mcp_filesystem_echo`) and event logs in `.nova/runtime/events.jsonl`.
