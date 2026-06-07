from contextlib import AsyncExitStack, asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from mcp_qnow.routes.catalog import router as catalog_router
from mcp_qnow.servers.registry import MCPMount, get_all_mounts
from mcp_qnow.toolkit.utility_toolkit.settings import get_settings

OPENAPI_TAGS = [
    {
        "name": "Hub",
        "description": "Health check and hub metadata. Start here to orient yourself.",
    },
    {
        "name": "Catalog",
        "description": (
            "Discover mounted MCP servers, their HTTP endpoints, and available tools. "
            "MCP protocol traffic uses POST on each server's `/mcp` sub-path."
        ),
    },
    {
        "name": "Config",
        "description": "Non-sensitive configuration status loaded from `.env`.",
    },
]


def _combine_lifespans(mounts: list[MCPMount]):
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with AsyncExitStack() as stack:
            for mount in mounts:
                if mount.asgi_app is not None:
                    await stack.enter_async_context(mount.mcp.session_manager.run())
            yield

    return lifespan


def create_app() -> FastAPI:
    mounts = get_all_mounts()
    app = FastAPI(
        title="MCP Toolkit Hub",
        description=(
            "Central FastAPI hub exposing multiple MCP servers over Streamable HTTP.\n\n"
            "## Quick links\n"
            "- **Catalog**: `GET /servers` — list all MCP servers\n"
            "- **Tools**: `GET /servers/{name}/tools` — tools per server\n"
            "- **Config**: `GET /config/status` — env configuration (no secrets)\n"
            "- **MCP endpoint**: `POST /mcp/{server}/mcp` — MCP protocol (use an MCP client)\n\n"
            "For Cursor/local dev, stdio entrypoints are defined in `.cursor/mcp.json`."
        ),
        version="0.1.0",
        openapi_tags=OPENAPI_TAGS,
        lifespan=_combine_lifespans(mounts),
    )

    app.include_router(catalog_router)

    @app.middleware("http")
    async def private_auth_middleware(request: Request, call_next):
        if request.url.path.startswith("/mcp/private"):
            settings = get_settings()
            if settings.mcp_private_token:
                auth_header = request.headers.get("Authorization", "")
                token = auth_header.removeprefix("Bearer ").strip()
                if token != settings.mcp_private_token:
                    return JSONResponse({"error": "Unauthorized"}, status_code=401)
        return await call_next(request)

    for mount in mounts:
        if mount.asgi_app is not None:
            app.mount(mount.path, mount.asgi_app)

    return app


app = create_app()
