import json
from typing import Any

import networkx as nx
from networkx.algorithms import community

from mcp_qnow.toolkit.utility_toolkit.json_response import err, ok


def build_graph_from_edges(edges_json: str) -> str:
    """Build a directed graph from a JSON list of {source, target, weight?} edges."""
    try:
        edges: list[dict[str, Any]] = json.loads(edges_json)
        graph = nx.DiGraph()
        for edge in edges:
            source = str(edge["source"])
            target = str(edge["target"])
            weight = edge.get("weight", 1.0)
            graph.add_edge(source, target, weight=weight)
        return ok(
            {
                "nodes": graph.number_of_nodes(),
                "edges": graph.number_of_edges(),
                "density": nx.density(graph),
                "is_directed": graph.is_directed(),
            }
        )
    except Exception as exc:
        return err(str(exc))


def _load_graph(edges_json: str) -> nx.DiGraph:
    edges: list[dict[str, Any]] = json.loads(edges_json)
    graph = nx.DiGraph()
    for edge in edges:
        graph.add_edge(str(edge["source"]), str(edge["target"]), weight=edge.get("weight", 1.0))
    return graph


def degree_centrality(edges_json: str, top_n: int = 10) -> str:
    try:
        graph = _load_graph(edges_json)
        scores = nx.degree_centrality(graph)
        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top_n]
        return ok({"ranking": [{"node": node, "score": score} for node, score in ranked]})
    except Exception as exc:
        return err(str(exc))


def pagerank(edges_json: str, top_n: int = 10, alpha: float = 0.85) -> str:
    try:
        graph = _load_graph(edges_json)
        scores = nx.pagerank(graph, alpha=alpha)
        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top_n]
        return ok({"ranking": [{"node": node, "score": score} for node, score in ranked]})
    except Exception as exc:
        return err(str(exc))


def detect_communities(edges_json: str) -> str:
    try:
        graph = _load_graph(edges_json)
        undirected = graph.to_undirected()
        communities = community.greedy_modularity_communities(undirected)
        result = [
            {"community_id": idx, "members": sorted(str(node) for node in members)}
            for idx, members in enumerate(communities)
        ]
        return ok({"communities": result, "count": len(result)})
    except Exception as exc:
        return err(str(exc))
