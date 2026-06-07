from dataclasses import dataclass

from mcp.server.fastmcp import FastMCP
from starlette.applications import Starlette


@dataclass
class MCPMount:
    name: str
    path: str
    mcp: FastMCP
    private: bool = False
    asgi_app: Starlette | None = None


def _build_asgi(mcp: FastMCP) -> Starlette:
    return mcp.streamable_http_app()


def get_public_mounts() -> list[MCPMount]:
    from mcp_qnow.servers.agent_memory_server import mcp as agent_memory_mcp
    from mcp_qnow.servers.chemistry_server import mcp as chemistry_mcp
    from mcp_qnow.servers.deepeval_server import mcp as deepeval_mcp
    from mcp_qnow.servers.graph_datascience_server import mcp as gds_mcp
    from mcp_qnow.servers.neo4j_server import mcp as neo4j_mcp
    from mcp_qnow.servers.quantum_pennylane_server import mcp as pennylane_mcp
    from mcp_qnow.servers.quantum_qiskit_server import mcp as qiskit_mcp

    mounts = [
        MCPMount("qiskit", "/mcp/qiskit", qiskit_mcp),
        MCPMount("gds", "/mcp/gds", gds_mcp),
        MCPMount("neo4j", "/mcp/neo4j", neo4j_mcp),
        MCPMount("pennylane", "/mcp/pennylane", pennylane_mcp),
        MCPMount("agent_memory", "/mcp/agent-memory", agent_memory_mcp),
        MCPMount("deepeval", "/mcp/deepeval", deepeval_mcp),
        MCPMount("chemistry", "/mcp/chemistry", chemistry_mcp),
    ]
    for mount in mounts:
        mount.asgi_app = _build_asgi(mount.mcp)
    return mounts


def get_private_mounts() -> list[MCPMount]:
    from mcp_qnow.private.zenziya_server import mcp as zenziya_mcp

    mount = MCPMount("zenziya", "/mcp/private/zenziya", zenziya_mcp, private=True)
    mount.asgi_app = _build_asgi(mount.mcp)
    return [mount]


def get_all_mounts() -> list[MCPMount]:
    return get_public_mounts() + get_private_mounts()
