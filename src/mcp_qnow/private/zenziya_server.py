from mcp.server.fastmcp import FastMCP

from mcp_qnow.toolkit.neo4j_toolkit import graph_tools

mcp = FastMCP(name="Zenziya Knowledge Graph Tools", stateless_http=True)


@mcp.tool()
def search_by_cedula(cedula: str) -> str:
    """Search for a person in the Zenziya knowledge graph by cedula number."""
    return graph_tools.search_by_cedula(cedula)


@mcp.tool()
def search_by_transaccion(transaccion: str) -> str:
    """Search for a financial transaction and related personas."""
    return graph_tools.search_by_transaccion(transaccion)


@mcp.tool()
def search_by_nombre(nombre: str) -> str:
    """Search personas by name (partial match)."""
    return graph_tools.search_by_nombre(nombre)


@mcp.tool()
def search_by_cuenta(cuenta: str) -> str:
    """Search client accounts and linked personas."""
    return graph_tools.search_by_cuenta(cuenta)


@mcp.tool()
def search_by_pattern(pattern: str) -> str:
    """Search transaction patterns by name or type."""
    return graph_tools.search_by_pattern(pattern)


@mcp.tool()
def search_by_degree_centrality(degree: int) -> str:
    """Find personas whose graph degree matches the given value."""
    return graph_tools.search_by_degree_centrality(degree)


@mcp.tool()
def get_high_degree_nodes(label: str = "Persona", limit: int = 10) -> str:
    """Return top nodes for a label ordered by relationship count."""
    return graph_tools.get_high_degree_nodes(label, limit)


@mcp.tool()
def analyze_network_structure() -> str:
    """Summarize node label distribution and relationship counts."""
    return graph_tools.analyze_network_structure()


def run_stdio() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run_stdio()
