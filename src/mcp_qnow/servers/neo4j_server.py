from mcp.server.fastmcp import FastMCP

from mcp_qnow.toolkit.neo4j_toolkit import cypher_tools

mcp = FastMCP(name="Neo4j Cypher Tools", stateless_http=True)


@mcp.tool()
def run_cypher(query: str, parameters_json: str = "{}") -> str:
    """Execute a parameterized Cypher query against the configured Neo4j database."""
    return cypher_tools.run_cypher(query, parameters_json)


@mcp.tool()
def list_schema() -> str:
    """List node labels and relationship types available in the Neo4j database."""
    return cypher_tools.list_schema()


@mcp.tool()
def explain_query(query: str) -> str:
    """Return the EXPLAIN plan for a Cypher query."""
    return cypher_tools.explain_query(query)


def run_stdio() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run_stdio()
