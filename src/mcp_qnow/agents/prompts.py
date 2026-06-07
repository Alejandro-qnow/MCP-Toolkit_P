"""System prompt composition with dynamic MCP tool catalog injection."""

from __future__ import annotations

from typing import Any

from mcp_qnow.agents.mcp_registry import DEFAULT_PROMPTS

TOOL_CATALOG_HEADER = """## Available MCP tools
The following tools are registered for this agent. Prefer calling them instead of guessing.
When a tool fits the user request, use it and cite the result in your answer.
"""


def format_tool_catalog(tools: list[Any]) -> str:
    """Render LangChain tools as markdown list for system prompt injection."""
    if not tools:
        return f"{TOOL_CATALOG_HEADER}\n- (no tools loaded)\n"

    lines = [TOOL_CATALOG_HEADER]
    for tool in tools:
        name = getattr(tool, "name", str(tool))
        description = (getattr(tool, "description", None) or "No description provided.").strip()
        # Keep one line per tool; truncate very long schema descriptions
        if len(description) > 400:
            description = description[:397] + "..."
        lines.append(f"- **{name}**: {description}")
    return "\n".join(lines) + "\n"


def compose_system_prompt(
    server_key: str,
    tools: list[Any],
    *,
    extra_instructions: str | None = None,
    base_prompt: str | None = None,
) -> str:
    """
    Build the full system prompt: domain role + dynamic tool catalog + optional extras.

    ``base_prompt`` overrides DEFAULT_PROMPTS when you need a custom role block.
    ``extra_instructions`` is appended after the tool catalog (guardrails, examples).
    """
    role = (base_prompt or DEFAULT_PROMPTS.get(server_key) or "").strip()
    if not role:
        role = "You are a helpful assistant with MCP tools."

    parts = [role, "", format_tool_catalog(tools).strip()]
    if extra_instructions:
        parts.extend(["", extra_instructions.strip()])
    return "\n".join(parts)
