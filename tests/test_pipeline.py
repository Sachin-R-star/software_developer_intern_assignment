import pytest
from fastapi.testclient import TestClient
from src.serve.app import app


@pytest.fixture
def client():
    return TestClient(app)


def test_api_status(client):
    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "target_companies" in data


def test_api_summaries(client):
    response = client.get("/api/summaries")
    assert response.status_code == 200
    summaries = response.json()
    assert isinstance(summaries, list)
    assert len(summaries) >= 1  # Should contain our loaded sample summaries


def test_api_summary_by_symbol(client):
    response = client.get("/api/summaries/INFY")
    assert response.status_code == 200
    data = response.json()
    assert data["nse_symbol"] == "INFY"
    assert "tldr" in data
    assert "key_metrics" in data


def test_api_summary_markdown(client):
    response = client.get("/api/summaries/INFY/markdown")
    assert response.status_code == 200
    assert "# Infosys Limited" in response.text


def test_websocket_connection(client):
    with client.websocket_connect("/ws") as websocket:
        data = websocket.receive_json()
        assert data["event"] == "CONNECTED"
        assert "message" in data["data"]
