# Requirements (Design Phase)

## Product Scope

Nova Agent CLI is a Claude-like coding agent for terminal-first project development.

## Functional Requirements

### R1. Interactive CLI Agent Loop
- Start a REPL session with user prompt input.
- Maintain conversation history and context window management.
- Support tool-use loop (model response -> tool call -> tool result -> continue).

### R2. Multi-Model Provider Integration
- Support providers: OpenAI, Anthropic, Gemini, OpenRouter, Ollama.
- Model profile system: named profiles with provider/model/base_url/temperature.
- Runtime command switch for profile selection.

### R3. API Key and Secret Management
- Load keys from env vars and local config file.
- Validate key presence before provider call.
- Never print raw keys in logs.

### R4. Tooling Layer
- Built-in tools: shell, file read/write/edit, web fetch, grep/glob.
- Safe command policy with allow/deny and risk levels.
- Tool execution timeout and retry policy.

### R5. MCP Integration
- Support MCP servers over stdio/HTTP/SSE.
- Load MCP server definitions from config.
- Discover MCP tools and expose them to the model loop.

### R6. Skills System
- Skills folder with metadata and instruction payload.
- Skill resolver by name, tags, and trigger phrases.
- Runtime skill attach/detach per session.

### R7. Coding Workflow Support
- Project-scoped working directory.
- Git status awareness and safe commit assistance.
- Optional autopilot mode for repetitive cycles.

### R8. Audit and Observability
- Structured JSONL logs for model/tool events.
- Session trace IDs and replay basics.
- Cost/latency metrics per run and per provider.

## Non-Functional Requirements

### N1. Platform
- Python 3.11+.
- Windows/macOS/Linux support.

### N2. Reliability
- Graceful failure handling for malformed model output/tool errors.
- Crash-safe persistence for session and task state.

### N3. Security
- Secret redaction in logs.
- Safety guard for destructive shell commands.

### N4. Extensibility
- Provider adapter interface.
- Tool registry plugin mechanism.
- MCP and skills as first-class extension points.

### N5. Performance
- Sub-2s CLI startup target in warm environment.
- Streaming model output support.

## Out of Scope (v1)
- GUI/web dashboard.
- Team collaboration backend.
- Enterprise RBAC/SSO.
