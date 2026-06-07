from pydantic import BaseModel, Field


class ServerInfo(BaseModel):
    name: str = Field(description="Server identifier")
    path: str = Field(description="HTTP mount path for the MCP Starlette app")
    mcp_endpoint: str = Field(description="Streamable HTTP MCP endpoint (POST)")
    private: bool = Field(description="Whether Bearer token auth is required")
    tool_count: int = Field(description="Number of tools exposed by this server")
    description: str | None = Field(default=None, description="MCP server name/instructions")


class ToolInfo(BaseModel):
    name: str
    title: str | None = None
    description: str | None = None


class ServerDetail(ServerInfo):
    tools: list[ToolInfo]


class ConfigStatus(BaseModel):
    neo4j_configured: bool = Field(description="NEO4J_PASSWORD is set")
    neo4j_uri: str
    neo4j_database: str
    private_auth_enabled: bool = Field(description="MCP_PRIVATE_TOKEN is set")
    ollama_base_url: str


class HubInfo(BaseModel):
    name: str
    version: str
    docs_url: str
    redoc_url: str
    health_url: str
    servers_url: str
    config_url: str
    server_count: int
