from fastapi.testclient import TestClient

from mcp_qnow.hub import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert len(data["servers"]) == 8


def test_hub_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "MCP Toolkit Hub"
    assert data["server_count"] == 8


def test_list_servers():
    response = client.get("/servers")
    assert response.status_code == 200
    servers = response.json()
    assert len(servers) == 8
    names = {s["name"] for s in servers}
    assert "qiskit" in names
    assert "zenziya" in names


def test_qiskit_tools():
    response = client.get("/servers/qiskit/tools")
    assert response.status_code == 200
    tools = response.json()
    assert len(tools) == 5
    assert any(t["name"] == "create_bell_circuit_tool" for t in tools)


def test_openapi_has_catalog_paths():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/" in paths
    assert "/servers" in paths
    assert "/config/status" in paths


def test_docs_html():
    response = client.get("/docs")
    assert response.status_code == 200
    assert "swagger-ui" in response.text


def test_guide_html():
    response = client.get("/guide")
    assert response.status_code == 200
    assert "Swagger UI" in response.text
    assert "localhost" in response.text or "127.0.0.1" in response.text


def test_config_status():
    response = client.get("/config/status")
    assert response.status_code == 200
    data = response.json()
    assert "neo4j_configured" in data
