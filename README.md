# MCP Toolkit

Collection of MCP servers for quantum computing, graph data science, Neo4j, agent memory, evaluation, and chemistry — mounted on a single FastAPI hub with stdio entrypoints for Cursor.

## Quick start

```bash
uv sync
uv run mcp-hub          # FastAPI hub at http://localhost:8000
uv run mcp-qiskit       # stdio MCP server for Cursor
uv run pytest tests/ -q
```

Open **http://localhost:8000/docs** (Swagger) or **http://localhost:8000/guide** (HTML landing page).

> Do **not** use `http://0.0.0.0:8000` in the browser — that address is for binding only. Uvicorn may print it in logs, but browsers need `localhost` or `127.0.0.1`.

Catalog API:
- `GET /` — hub overview
- `GET /servers` — all MCP servers and their HTTP paths
- `GET /servers/{name}/tools` — tools available on each server
- `GET /config/status` — env configuration (no secrets exposed)

Copy `.env.example` to `.env` and configure Neo4j / private token as needed.

## Architecture

- `src/mcp_qnow/toolkit/` — pure Python tool logic
- `src/mcp_qnow/servers/` — public FastMCP servers
- `src/mcp_qnow/private/` — authenticated MCP (Zenziya)
- `src/mcp_qnow/hub.py` — FastAPI app mounting all HTTP MCP endpoints
- `.cursor/mcp.json` — local stdio servers for Cursor

## LangGraph Studio

Graphs are defined in `langgraph.json` and built via `core_agent.build_graph()`:

```bash
uv run langgraph dev          # Studio API on http://127.0.0.1:2024
uv run python -m mcp_qnow.agents.qiskit_agent   # CLI smoke test (requires Ollama)
```

Each graph module lives under `src/mcp_qnow/agents/graphs/` and exports a compiled `graph` object.

System prompts include a **dynamic tool catalog** (`prompts.compose_system_prompt`) built from the tools loaded for each server.

Agent verification order: see `AGENT_ORDER` in `mcp_registry.py` (qiskit → chemistry → … → zenziya).

Environment:
- `AGENT_LLM_PROVIDER` — `ollama` or `openai`
- `AGENT_MCP_TRANSPORT` — `stdio` (default) or `http` (requires `mcp-hub` running)
