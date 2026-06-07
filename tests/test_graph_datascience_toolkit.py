import json

from mcp_qnow.toolkit.graph_datascience_toolkit import networkx_tools


SAMPLE_EDGES = json.dumps(
    [
        {"source": "a", "target": "b"},
        {"source": "b", "target": "c"},
        {"source": "c", "target": "a"},
        {"source": "a", "target": "d"},
    ]
)


def _payload(raw: str) -> dict:
    return json.loads(raw)


def test_build_graph_from_edges():
    result = _payload(networkx_tools.build_graph_from_edges(SAMPLE_EDGES))
    assert result["ok"] is True
    assert result["data"]["nodes"] == 4


def test_degree_centrality():
    result = _payload(networkx_tools.degree_centrality(SAMPLE_EDGES, top_n=2))
    assert result["ok"] is True
    assert len(result["data"]["ranking"]) == 2


def test_pagerank():
    result = _payload(networkx_tools.pagerank(SAMPLE_EDGES, top_n=3))
    assert result["ok"] is True
    assert len(result["data"]["ranking"]) == 3


def test_detect_communities():
    result = _payload(networkx_tools.detect_communities(SAMPLE_EDGES))
    assert result["ok"] is True
    assert result["data"]["count"] >= 1
