# Project Goal

Build a Claude-like command-line AI agent development tool that can:

1. Run an interactive agent loop in terminal.
2. Connect to multiple model providers with user-managed API keys.
3. Load and execute local skills for project-specific workflows.
4. Connect to MCP servers (stdio/HTTP/SSE) and expose MCP tools to the agent.
5. Provide a safe, auditable coding workflow (tool logs, approval modes, retries, basic sandbox policy).

Non-goals for initial release:
- Full web UI.
- Enterprise identity/OAuth.
- Distributed multi-node orchestration.
