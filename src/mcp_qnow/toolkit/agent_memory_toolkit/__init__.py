from mcp_qnow.toolkit.utility_toolkit.json_response import err, ok
from mcp_qnow.toolkit.utility_toolkit.settings import get_settings


def _memory_client():
    from neo4j_agent_memory import MemoryClient, MemoryConfig, Neo4jConfig

    settings = get_settings()
    if not settings.neo4j_password:
        raise ValueError("NEO4J_PASSWORD is required for agent memory operations")
    config = MemoryConfig(
        neo4j=Neo4jConfig(
            uri=settings.neo4j_uri,
            username=settings.neo4j_user,
            password=settings.neo4j_password,
            database=settings.neo4j_database,
        )
    )
    return MemoryClient(config)


def memory_status() -> str:
    settings = get_settings()
    configured = bool(settings.neo4j_password)
    return ok(
        {
            "neo4j_configured": configured,
            "database": settings.neo4j_database,
            "capabilities": [
                "short_term_memory",
                "long_term_memory",
                "reasoning_traces",
            ],
        }
    )


def store_memory_entry(session_id: str, content: str, memory_type: str = "short_term") -> str:
    try:
        client = _memory_client()
        if memory_type == "long_term":
            entry_id = client.long_term.add(content=content, session_id=session_id)
        else:
            entry_id = client.short_term.add_message(session_id=session_id, role="user", content=content)
        return ok({"entry_id": str(entry_id), "session_id": session_id, "memory_type": memory_type})
    except Exception as exc:
        return err(str(exc))


def search_memory(session_id: str, query: str, limit: int = 5) -> str:
    try:
        client = _memory_client()
        context = client.short_term.get_context(session_id=session_id, query=query, limit=limit)
        return ok({"session_id": session_id, "query": query, "context": context})
    except Exception as exc:
        return err(str(exc))
