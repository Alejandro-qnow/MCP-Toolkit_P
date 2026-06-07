from typing import Any

from graphdatascience import GraphDataScience

from mcp_qnow.toolkit.utility_toolkit.json_response import err, ok
from mcp_qnow.toolkit.utility_toolkit.settings import get_settings


def _gds_client() -> GraphDataScience:
    settings = get_settings()
    if not settings.neo4j_password:
        raise ValueError("NEO4J_PASSWORD is required for GDS operations")
    return GraphDataScience(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password),
        database=settings.neo4j_database,
    )


def project_neo4j_graph(
    graph_name: str,
    node_projection: str,
    relationship_projection: str,
) -> str:
    try:
        gds = _gds_client()
        if gds.graph.exists(graph_name).exists:
            gds.graph.drop(graph_name)
        result = gds.graph.project(
            graph_name,
            node_projection,
            relationship_projection,
        )
        return ok(
            {
                "graph_name": graph_name,
                "node_count": result.node_count,
                "relationship_count": result.relationship_count,
            }
        )
    except Exception as exc:
        return err(str(exc))


def gds_degree_centrality(graph_name: str, top_n: int = 10) -> str:
    try:
        gds = _gds_client()
        df = gds.degree.stream(graph_name).sort_values("score", ascending=False).head(top_n)
        rows: list[dict[str, Any]] = df.to_dict(orient="records")
        return ok({"graph_name": graph_name, "ranking": rows})
    except Exception as exc:
        return err(str(exc))


def gds_louvain(graph_name: str) -> str:
    try:
        gds = _gds_client()
        result = gds.louvain.stream(graph_name)
        communities = result.groupby("communityId").size().to_dict()
        return ok(
            {
                "graph_name": graph_name,
                "community_sizes": {str(k): int(v) for k, v in communities.items()},
                "node_sample": result.head(20).to_dict(orient="records"),
            }
        )
    except Exception as exc:
        return err(str(exc))
