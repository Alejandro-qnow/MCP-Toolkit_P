from mcp.server.fastmcp import FastMCP

from mcp_qnow.toolkit.graph_datascience_toolkit import gds_tools, networkx_tools

mcp = FastMCP(name="Graph Data Science Tools", stateless_http=True)


@mcp.tool()
def build_graph_from_edges(edges_json: str) -> str:
    """Build an in-memory directed graph from JSON edges and return summary stats."""
    return networkx_tools.build_graph_from_edges(edges_json)


@mcp.tool()
def degree_centrality(edges_json: str, top_n: int = 10) -> str:
    """Compute degree centrality on a NetworkX graph defined by JSON edges."""
    return networkx_tools.degree_centrality(edges_json, top_n)


@mcp.tool()
def pagerank(edges_json: str, top_n: int = 10, alpha: float = 0.85) -> str:
    """Compute PageRank on a NetworkX graph defined by JSON edges."""
    return networkx_tools.pagerank(edges_json, top_n, alpha)


@mcp.tool()
def detect_communities(edges_json: str) -> str:
    """Detect communities using greedy modularity on a NetworkX graph."""
    return networkx_tools.detect_communities(edges_json)


@mcp.tool()
def project_neo4j_graph(graph_name: str, node_projection: str, relationship_projection: str) -> str:
    """Project an in-database Neo4j graph into GDS (requires Neo4j GDS plugin)."""
    return gds_tools.project_neo4j_graph(graph_name, node_projection, relationship_projection)


@mcp.tool()
def gds_degree_centrality(graph_name: str, top_n: int = 10) -> str:
    """Stream degree centrality scores from a projected GDS graph."""
    return gds_tools.gds_degree_centrality(graph_name, top_n)


@mcp.tool()
def gds_louvain(graph_name: str) -> str:
    """Run Louvain community detection on a projected GDS graph."""
    return gds_tools.gds_louvain(graph_name)


def run_stdio() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run_stdio()
