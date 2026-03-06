# Runtime Evidence

This file captures the self-debug and runtime validation evidence for MVP completion.

## Commands Executed

```bash
python -m pytest -q
python -m nova_cli.cli doctor --config "nova.config.toml"
python -m nova_cli.cli mcp --config "nova.config.toml"
python -m nova_cli.cli skills --config "nova.config.toml"
python -m nova_cli.cli chat "list files" --config "nova.config.toml"
python -m nova_cli.cli chat "please use mcp" --config "nova.config.toml"
python verify_nova_mvp.py
```

## Key Console Outputs

- Unit tests: `4 passed`
- Doctor summary includes tools, MCP tools, and skills counts.
- MCP discovery shows `mcp_filesystem_echo`.
- Chat with MCP prompt returns completed tool execution response.
- End-to-end verification script reports all PASS lines.

## Event Log Validation

Event file: `.nova/runtime/events.jsonl`

Validated that it contains:
- `model_call`
- `model_response`
- `tool_call`
- `tool_result`
- MCP tool call evidence for `mcp_filesystem_echo`
