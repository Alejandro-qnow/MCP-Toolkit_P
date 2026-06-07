"""Shared async helpers for MCP + LangGraph (prefer core_agent.build_graph)."""

from langgraph.graph.state import CompiledStateGraph

from mcp_qnow.agents.core_agent import build_graph_async


async def create_stdio_graph(
    server_key: str,
    prompt: str | None = None,
) -> CompiledStateGraph:
    """Build a ReAct graph for the given MCP server (stdio transport)."""
    return await build_graph_async(server_key, transport="stdio", prompt=prompt)


async def create_http_graph(
    server_key: str,
    prompt: str | None = None,
) -> CompiledStateGraph:
    """Build a ReAct graph using the running mcp-hub (HTTP transport)."""
    return await build_graph_async(server_key, transport="http", prompt=prompt)
