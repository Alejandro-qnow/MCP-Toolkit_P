import pytest

from mcp_qnow.agents.core_agent import build_graph, load_tools
from mcp_qnow.agents.mcp_registry import list_server_keys


@pytest.mark.parametrize("server_key", list_server_keys())
def test_build_graph_imports(server_key: str):
    graph = build_graph(server_key)
    assert graph is not None
    assert hasattr(graph, "invoke")


def test_qiskit_tools_loaded():
    tools = load_tools("qiskit")
    assert len(tools) >= 5
    names = {tool.name for tool in tools}
    assert "create_bell_circuit_tool" in names
