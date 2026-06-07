import uvicorn

from mcp_qnow.toolkit.utility_toolkit.settings import get_settings, hub_base_url


def _print_startup_banner() -> None:
    base = hub_base_url()
    print("\n  MCP Toolkit Hub")
    print(f"  Swagger UI : {base}/docs")
    print(f"  ReDoc      : {base}/redoc")
    print(f"  Catalog    : {base}/servers")
    print(f"  Health     : {base}/health")
    print("  Do not open http://0.0.0.0:8000 in the browser — use localhost instead.\n")


def run() -> None:
    settings = get_settings()
    _print_startup_banner()
    uvicorn.run(
        "mcp_qnow.hub:app",
        host=settings.mcp_hub_host,
        port=settings.mcp_hub_port,
        reload=False,
    )


if __name__ == "__main__":
    run()
