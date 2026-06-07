from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    neo4j_uri: str = "neo4j://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = ""
    neo4j_database: str = "neo4j"
    mcp_private_token: str = ""
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    openai_model: str = "gpt-4o-mini"
    agent_llm_provider: str = "ollama"
    agent_mcp_transport: str = "stdio"
    mcp_hub_host: str = "127.0.0.1"
    mcp_hub_port: int = 8000


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()


def hub_base_url() -> str:
    """Browser-safe base URL (never use 0.0.0.0 in the browser)."""
    settings = get_settings()
    host = "localhost" if settings.mcp_hub_host in ("0.0.0.0", "::") else settings.mcp_hub_host
    return f"http://{host}:{settings.mcp_hub_port}"
