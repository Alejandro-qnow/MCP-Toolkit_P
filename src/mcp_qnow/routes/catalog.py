from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse

from mcp_qnow.schemas.catalog import ConfigStatus, HubInfo, ServerDetail, ServerInfo, ToolInfo
from mcp_qnow.servers.registry import MCPMount, get_all_mounts
from mcp_qnow.toolkit.utility_toolkit.settings import get_settings, hub_base_url

MCP_HTTP_SUFFIX = "/mcp"

router = APIRouter()


async def _server_info(mount: MCPMount) -> ServerInfo:
    tools = await mount.mcp.list_tools()
    return ServerInfo(
        name=mount.name,
        path=mount.path,
        mcp_endpoint=f"{mount.path}{MCP_HTTP_SUFFIX}",
        private=mount.private,
        tool_count=len(tools),
        description=mount.mcp.name,
    )


async def _tool_infos(mount: MCPMount) -> list[ToolInfo]:
    tools = await mount.mcp.list_tools()
    return [
        ToolInfo(
            name=tool.name,
            title=tool.title,
            description=tool.description,
        )
        for tool in tools
    ]


def _find_mount(server_name: str, mounts: list[MCPMount]) -> MCPMount:
    for mount in mounts:
        if mount.name == server_name:
            return mount
    raise HTTPException(status_code=404, detail=f"Server '{server_name}' not found")


@router.get("/", response_model=HubInfo, tags=["Hub"])
async def hub_info() -> HubInfo:
    mounts = get_all_mounts()
    return HubInfo(
        name="MCP Toolkit Hub",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        health_url="/health",
        servers_url="/servers",
        config_url="/config/status",
        server_count=len(mounts),
    )


@router.get("/health", tags=["Hub"])
async def health() -> dict:
    mounts = get_all_mounts()
    return {
        "status": "ok",
        "servers": [mount.name for mount in mounts],
    }


@router.get("/servers", response_model=list[ServerInfo], tags=["Catalog"])
async def list_servers() -> list[ServerInfo]:
    mounts = get_all_mounts()
    return [await _server_info(mount) for mount in mounts]


@router.get("/servers/{server_name}", response_model=ServerDetail, tags=["Catalog"])
async def get_server(server_name: str) -> ServerDetail:
    mount = _find_mount(server_name, get_all_mounts())
    info = await _server_info(mount)
    tools = await _tool_infos(mount)
    return ServerDetail(**info.model_dump(), tools=tools)


@router.get("/servers/{server_name}/tools", response_model=list[ToolInfo], tags=["Catalog"])
async def list_server_tools(server_name: str) -> list[ToolInfo]:
    mount = _find_mount(server_name, get_all_mounts())
    return await _tool_infos(mount)


@router.get("/config/status", response_model=ConfigStatus, tags=["Config"])
async def config_status() -> ConfigStatus:
    settings = get_settings()
    return ConfigStatus(
        neo4j_configured=bool(settings.neo4j_password),
        neo4j_uri=settings.neo4j_uri,
        neo4j_database=settings.neo4j_database,
        private_auth_enabled=bool(settings.mcp_private_token),
        ollama_base_url=settings.ollama_base_url,
    )


@router.get("/guide", response_class=HTMLResponse, include_in_schema=False)
async def guide() -> HTMLResponse:
    base = hub_base_url()
    mounts = get_all_mounts()
    rows = "".join(
        f"<tr><td>{m.name}</td><td><code>{m.path}/mcp</code></td>"
        f"<td>{'yes' if m.private else 'no'}</td></tr>"
        for m in mounts
    )
    html = f"""<!DOCTYPE html>
        <html lang="en"><head><meta charset="utf-8"><title>MCP Toolkit Hub</title>
        <style>
        body {{ font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; }}
        a {{ color: #2563eb; }} code {{ background: #f1f5f9; padding: 2px 6px; border-radius: 4px; }}
        table {{ border-collapse: collapse; width: 100%; }} th, td {{ border: 1px solid #e2e8f0; padding: 8px; text-align: left; }}
        </style></head><body>
        <h1>MCP Toolkit Hub</h1>
        <p>Use these URLs in your browser (not <code>0.0.0.0</code>):</p>
        <ul>
        <li><a href="{base}/docs">Swagger UI</a> — interactive API catalog</li>
        <li><a href="{base}/redoc">ReDoc</a> — API reference</li>
        <li><a href="{base}/servers">GET /servers</a> — JSON catalog of MCP servers</li>
        <li><a href="{base}/health">GET /health</a> — health check</li>
        </ul>
        <h2>MCP HTTP endpoints (POST, MCP client)</h2>
        <table><tr><th>Server</th><th>Endpoint</th><th>Private</th></tr>{rows}</table>
        </body></html>"""
    return HTMLResponse(html)
