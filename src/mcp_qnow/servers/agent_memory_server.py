from mcp.server.fastmcp import FastMCP

from mcp_qnow.toolkit import agent_memory_toolkit

mcp = FastMCP(name="Agent Memory Tools", stateless_http=True)


@mcp.tool()
def memory_status() -> str:
    """Report whether Neo4j-backed agent memory is configured."""
    return agent_memory_toolkit.memory_status()


@mcp.tool()
def store_memory_entry(session_id: str, content: str, memory_type: str = "short_term") -> str:
    """Store a memory entry for an agent session."""
    return agent_memory_toolkit.store_memory_entry(session_id, content, memory_type)


@mcp.tool()
def search_memory(session_id: str, query: str, limit: int = 5) -> str:
    """Search stored memories for a session."""
    return agent_memory_toolkit.search_memory(session_id, query, limit)


def run_stdio() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run_stdio()
