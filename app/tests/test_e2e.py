"""
End-to-end tests for the AI Agent system.
"""

import pytest
from fastapi.testclient import TestClient
from app.api.main import app


@pytest.fixture
def client():
    """Create test client for FastAPI app."""
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_status_endpoint(client):
    """Test status endpoint."""
    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    
    assert "status" in data
    assert "ollama" in data
    assert "chroma" in data
    assert "tools" in data


def test_list_tools(client):
    """Test listing available tools."""
    response = client.get("/api/tools")
    assert response.status_code == 200
    data = response.json()
    
    assert "tools" in data
    assert isinstance(data["tools"], list)
    assert len(data["tools"]) >= 2


def test_execute_calculator_tool(client):
    """Test executing calculator tool."""
    response = client.post(
        "/api/tools/calculator",
        json={"parameters": {"expression": "10 + 5"}},
        headers={"X-Tool-Token": "my_demo_token_change_in_production"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["result"] == 15.0


def test_tool_auth_required(client):
    """Test that tool endpoints require authentication."""
    response = client.post(
        "/api/tools/calculator",
        json={"parameters": {"expression": "10 + 5"}},
        headers={"X-Tool-Token": "wrong_token"}
    )
    
    assert response.status_code == 401


def test_query_non_streaming(client):
    """Test non-streaming query."""
    response = client.post(
        "/api/query",
        json={
            "query": "What is Python?",
            "stream": False
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "text" in data
    assert "sources" in data
    assert isinstance(data["sources"], list)
