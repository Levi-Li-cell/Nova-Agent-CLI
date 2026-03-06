# Solution Architecture (Design Phase)

## High-Level Modules

1. `cli/`
- Command entrypoint and subcommands (`chat`, `run`, `config`, `mcp`, `skills`, `doctor`).

2. `core/agent_loop/`
- Message state machine.
- Tool-use orchestration loop.
- Streaming output handling.

3. `core/providers/`
- Provider adapter interface.
- Adapters: OpenAI, Anthropic, Gemini, OpenRouter, Ollama.

4. `core/tools/`
- Tool registry.
- Built-in tool implementations.
- Safety policy and retry wrappers.

5. `core/mcp/`
- MCP client manager.
- Server lifecycle and tool discovery.
- MCP tool proxy binding into local tool registry.

6. `core/skills/`
- Skill manifests and markdown instructions.
- Skill matching and runtime injection.

7. `core/session/`
- Conversation persistence.
- Trace and event logging.

8. `core/observability/`
- Cost and latency aggregation.
- JSONL event schema.

9. `core/config/`
- Layered config resolution (defaults -> file -> env -> cli flags).

## Data Flow

1. User prompt enters CLI.
2. Agent loop calls selected provider adapter.
3. Adapter returns text and/or tool calls.
4. Tool calls are routed to local tools or MCP tool proxies.
5. Tool results are appended to conversation.
6. Loop continues until final answer.
7. Session events and metrics are persisted.

## Safety Model

- Shell commands pass policy check before execution.
- Risky commands require explicit confirmation mode (configurable).
- Secrets in tool/model payloads are redacted before log write.

## Configuration Strategy

- `nova.config.toml` in project root.
- Optional global config in user home.
- Env var override for secrets and endpoints.

## MVP Deliverables

- CLI chat loop with streaming.
- At least 2 cloud providers + Ollama local provider.
- Skills loading from local folder.
- MCP stdio support (baseline) with at least one sample server.
- Audit logs + minimal cost/latency report.
