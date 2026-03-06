# Task Backlog (Pre-Development)

## Phase 0 - Foundation
- [x] T0-001 Initialize Python project scaffold and packaging.
- [x] T0-002 Add baseline CLI app with Typer.
- [x] T0-003 Add config loader (`nova.config.toml` + env overrides).
- [x] T0-004 Add logging framework and JSONL event writer.

## Phase 1 - Agent Core
- [x] T1-001 Implement conversation message models.
- [x] T1-002 Implement core agent loop with tool-call cycle.
- [x] T1-003 Implement streaming output renderer in terminal.
- [x] T1-004 Add loop error handling for malformed tool calls.

## Phase 2 - Provider Integrations
- [x] T2-001 Provider adapter interface and registry.
- [x] T2-002 OpenAI adapter.
- [x] T2-003 Anthropic adapter.
- [x] T2-004 Gemini adapter.
- [x] T2-005 Ollama adapter.
- [x] T2-006 OpenRouter adapter.

## Phase 3 - Tools and Safety
- [x] T3-001 Tool registry and metadata schema.
- [x] T3-002 Implement shell tool with timeout.
- [x] T3-003 Implement file read/write/edit tools.
- [x] T3-004 Implement web fetch and grep/glob helpers.
- [x] T3-005 Implement safety policy (allow/deny + risk labels).

## Phase 4 - MCP and Skills
- [x] T4-001 MCP server config schema.
- [x] T4-002 MCP stdio client integration.
- [x] T4-003 MCP tool discovery and proxy execution.
- [x] T4-004 Skills manifest format and loader.
- [x] T4-005 Runtime skill resolver by trigger/tag.

## Phase 5 - Dev Workflow & Observability
- [ ] T5-001 Git-aware helper commands (`status`, `diff` summary).
- [x] T5-002 Session persistence and replay.
- [x] T5-003 Cost/latency collection and report command.
- [x] T5-004 Doctor command for provider/key/mcp validation.

## Phase 6 - Hardening and Release
- [x] T6-001 Unit tests for core loop and adapters.
- [x] T6-002 Integration tests for MCP + skills path.
- [x] T6-003 Security review (secret redaction and shell policy).
- [x] T6-004 Documentation and quickstart.
- [x] T6-005 v0.1.0 release packaging.
