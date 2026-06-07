from mcp_qnow.agents.core_agent import build_graph, load_tools
from mcp_qnow.agents.prompts import compose_system_prompt, format_tool_catalog
from mcp_qnow.agents.mcp_registry import AGENT_ORDER, MCP_CLI, list_server_keys


def test_agent_order_matches_servers():
    assert set(AGENT_ORDER) == set(MCP_CLI.keys())


def test_format_tool_catalog_lists_names():
    tools = load_tools("qiskit")
    catalog = format_tool_catalog(tools)
    assert "create_bell_circuit_tool" in catalog
    assert "## Available MCP tools" in catalog


def test_compose_system_prompt_injects_tools():
    tools = load_tools("qiskit")
    prompt = compose_system_prompt("qiskit", tools)
    assert "quantum computing" in prompt.lower() or "Qiskit" in prompt
    assert "simulate_circuit_tool" in prompt


def test_build_graph_uses_dynamic_prompt(monkeypatch):
    captured: dict = {}

    def fake_create_react_agent(llm, tools, prompt=None, **kwargs):
        captured["prompt"] = prompt
        from langgraph.prebuilt import create_react_agent as real

        return real(llm, tools, prompt=prompt, **kwargs)

    monkeypatch.setattr("mcp_qnow.agents.core_agent.create_react_agent", fake_create_react_agent)
    build_graph("chemistry")
    assert captured["prompt"] is not None
    assert "molecular_weight" in captured["prompt"] or "chemistry" in captured["prompt"].lower()


def test_run_agent_once_works_inside_event_loop(monkeypatch):
    import asyncio

    from mcp_qnow.agents.core_agent import run_agent_once

    async def fake_build_graph_async(*args, **kwargs):
        class FakeGraph:
            async def ainvoke(self, state):
                return {"messages": [{"role": "assistant", "content": "ok"}]}

        return FakeGraph()

    monkeypatch.setattr(
        "mcp_qnow.agents.core_agent.build_graph_async",
        fake_build_graph_async,
    )

    async def exercise():
        return await run_agent_once("qiskit", "hello")

    result = asyncio.run(exercise())
    assert result["messages"][-1]["content"] == "ok"
