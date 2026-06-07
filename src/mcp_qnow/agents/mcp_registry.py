"""MCP server connection presets for LangGraph agents (stdio + HTTP)."""

from __future__ import annotations

from typing import Literal

from langchain_mcp_adapters.sessions import Connection, StdioConnection, StreamableHttpConnection

from mcp_qnow.toolkit.utility_toolkit.settings import get_settings, hub_base_url

McpTransport = Literal["stdio", "http"]

# CLI script name per server (matches pyproject [project.scripts])
MCP_CLI: dict[str, str] = {
    "qiskit": "mcp-qiskit",
    "gds": "mcp-gds",
    "neo4j": "mcp-neo4j",
    "pennylane": "mcp-pennylane",
    "agent_memory": "mcp-agent-memory",
    "deepeval": "mcp-deepeval",
    "chemistry": "mcp-chemistry",
    "zenziya": "mcp-zenziya",
}

# HTTP mount path (must match servers/registry.py)
MCP_HTTP_PATH: dict[str, str] = {
    "qiskit": "/mcp/qiskit/mcp",
    "gds": "/mcp/gds/mcp",
    "neo4j": "/mcp/neo4j/mcp",
    "pennylane": "/mcp/pennylane/mcp",
    "agent_memory": "/mcp/agent-memory/mcp",
    "deepeval": "/mcp/deepeval/mcp",
    "chemistry": "/mcp/chemistry/mcp",
    "zenziya": "/mcp/private/zenziya/mcp",
}

PRIVATE_SERVERS = {"zenziya"}

# Recommended order to implement / verify agents (simplest → most dependencies)
AGENT_ORDER: list[str] = [
    "qiskit",       # 1 — piloto, sin deps externas
    "chemistry",    # 2 — parser local
    "gds",          # 3 — NetworkX in-memory; GDS opcional
    "pennylane",    # 4 — simulación local
    "neo4j",        # 5 — requiere Neo4j
    "agent_memory", # 6 — Neo4j + neo4j-agent-memory
    "deepeval",     # 7 — requiere LLM eval API
    "zenziya",      # 8 — private + Neo4j + token HTTP
]

# Default user prompts for notebook / smoke tests
NOTEBOOK_PROMPTS: dict[str, str] = {
    "qiskit": "Create a Bell circuit, simulate it with 256 shots, and summarize the results.",
    "chemistry": "What is the molecular weight of C6H12O6? Show your steps.",
    "gds": (
        'Build a graph from edges [{"source":"a","target":"b"},'
        '{"source":"b","target":"c"},{"source":"c","target":"a"}] '
        "and report the top 3 nodes by degree centrality."
    ),
    "pennylane": "Measure the PauliZ expectation on a Hadamard-prepared qubit.",
    "neo4j": "List node labels and relationship types in the database.",
    "agent_memory": "Report memory_status and explain whether Neo4j is configured.",
    "deepeval": "List the evaluation tools you have available and when to use each.",
    "zenziya": "List the investigation tools available for the knowledge graph.",
}

DEFAULT_PROMPTS: dict[str, str] = {
    "qiskit": (
        "You are a quantum computing assistant with Qiskit MCP tools. "
        "Build circuits, simulate them, and explain results clearly."
    ),
    "gds": (
        "You are a graph data science assistant. Use NetworkX tools in-memory "
        "and GDS tools when Neo4j is configured."
    ),
    "neo4j": (
        "You are a Neo4j assistant. Run parameterized Cypher, inspect schema, "
        "and explain query plans."
    ),
    "pennylane": (
        "You are a PennyLane quantum ML assistant. Create QNodes, compute "
        "gradients, and interpret measurements."
    ),
    "agent_memory": (
        "You are an agent with episodic memory tools. Store and retrieve context "
        "per session."
    ),
    "deepeval": (
        "You are an LLM evaluation assistant using DeepEval metrics."
    ),
    "chemistry": (
        "You are a chemistry assistant. Parse formulas and compute molecular weights."
    ),
    "zenziya": (
        "You are a financial knowledge-graph investigator for Zenziya. "
        "Search personas, transactions, accounts, and network structure."
    ),
}


def _stdio_connection(server_key: str) -> StdioConnection:
    cli = MCP_CLI[server_key]
    return {
        "transport": "stdio",
        "command": "uv",
        "args": ["run", cli],
    }


def _http_connection(server_key: str) -> StreamableHttpConnection:
    settings = get_settings()
    base = hub_base_url()
    path = MCP_HTTP_PATH[server_key]
    headers: dict[str, str] | None = None
    if server_key in PRIVATE_SERVERS and settings.mcp_private_token:
        headers = {"Authorization": f"Bearer {settings.mcp_private_token}"}
    conn: StreamableHttpConnection = {
        "transport": "streamable_http",
        "url": f"{base}{path}",
    }
    if headers:
        conn["headers"] = headers
    return conn


def get_connection(server_key: str, transport: McpTransport | None = None) -> Connection:
    if server_key not in MCP_CLI:
        raise KeyError(f"Unknown MCP server '{server_key}'. Expected one of: {list(MCP_CLI)}")
    mode = transport or get_settings().agent_mcp_transport
    if mode == "stdio":
        return _stdio_connection(server_key)
    if mode == "http":
        return _http_connection(server_key)
    raise ValueError(f"Invalid transport '{mode}'. Use 'stdio' or 'http'.")


def list_server_keys() -> list[str]:
    return list(AGENT_ORDER)
