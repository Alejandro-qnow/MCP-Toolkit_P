"""Reusable MCP + LangGraph ReAct agent factory for Studio and CLI runners."""

from __future__ import annotations

import asyncio
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langchain_ollama.chat_models import ChatOllama
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import create_react_agent

from mcp_qnow.agents.mcp_registry import DEFAULT_PROMPTS, McpTransport, get_connection
from mcp_qnow.agents.prompts import compose_system_prompt
from mcp_qnow.toolkit.utility_toolkit.settings import get_settings


def get_llm(provider: str | None = None) -> BaseChatModel:
    settings = get_settings()
    provider = provider or settings.agent_llm_provider
    if provider == "ollama":
        return ChatOllama(
            model=settings.ollama_model,
            temperature=0.0,
            base_url=settings.ollama_base_url,
        )
    if provider == "openai":
        return ChatOpenAI(model=settings.openai_model, temperature=0.0)
    raise ValueError(f"Invalid LLM provider '{provider}'. Use 'ollama' or 'openai'.")


async def load_tools_async(
    server_key: str,
    transport: McpTransport | None = None,
) -> list[Any]:
    connection = get_connection(server_key, transport)
    client = MultiServerMCPClient({server_key: connection})
    return await client.get_tools(server_name=server_key)


def _run_async(coro):
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    raise RuntimeError(
        "Cannot load MCP tools synchronously inside a running event loop. "
        "Use load_tools_async() instead."
    )


def load_tools(server_key: str, transport: McpTransport | None = None) -> list[Any]:
    return _run_async(load_tools_async(server_key, transport))


def _resolve_system_prompt(
    server_key: str,
    tools: list[Any],
    *,
    prompt: str | None = None,
    extra_instructions: str | None = None,
    inject_tool_catalog: bool = True,
) -> str:
    if inject_tool_catalog:
        return compose_system_prompt(
            server_key,
            tools,
            base_prompt=prompt,
            extra_instructions=extra_instructions,
        )
    return prompt or DEFAULT_PROMPTS.get(
        server_key,
        "You are a helpful assistant with MCP tools.",
    )


def _create_graph_from_tools(
    server_key: str,
    tools: list[Any],
    *,
    provider: str | None = None,
    prompt: str | None = None,
    extra_instructions: str | None = None,
    inject_tool_catalog: bool = True,
) -> CompiledStateGraph:
    llm = get_llm(provider)
    system_prompt = _resolve_system_prompt(
        server_key,
        tools,
        prompt=prompt,
        extra_instructions=extra_instructions,
        inject_tool_catalog=inject_tool_catalog,
    )
    return create_react_agent(llm, tools, prompt=system_prompt)


async def build_graph_async(
    server_key: str,
    *,
    provider: str | None = None,
    transport: McpTransport | None = None,
    prompt: str | None = None,
    extra_instructions: str | None = None,
    inject_tool_catalog: bool = True,
) -> CompiledStateGraph:
    """Build a ReAct agent graph inside a running event loop (notebooks, async CLI)."""
    tools = await load_tools_async(server_key, transport)
    return _create_graph_from_tools(
        server_key,
        tools,
        provider=provider,
        prompt=prompt,
        extra_instructions=extra_instructions,
        inject_tool_catalog=inject_tool_catalog,
    )


def build_graph(
    server_key: str,
    *,
    provider: str | None = None,
    transport: McpTransport | None = None,
    prompt: str | None = None,
    extra_instructions: str | None = None,
    inject_tool_catalog: bool = True,
) -> CompiledStateGraph:
    """Build a compiled ReAct agent graph for LangGraph Studio (sync import, no running loop)."""
    tools = load_tools(server_key, transport)
    return _create_graph_from_tools(
        server_key,
        tools,
        provider=provider,
        prompt=prompt,
        extra_instructions=extra_instructions,
        inject_tool_catalog=inject_tool_catalog,
    )


async def run_agent_once(
    server_key: str,
    user_message: str,
    *,
    provider: str | None = None,
    transport: McpTransport | None = None,
    prompt: str | None = None,
    extra_instructions: str | None = None,
) -> dict:
    graph = build_graph(
        server_key,
        provider=provider,
        transport=transport,
        prompt=prompt,
        extra_instructions=extra_instructions,
    )
    return await graph.ainvoke({"messages": [{"role": "user", "content": user_message}]})