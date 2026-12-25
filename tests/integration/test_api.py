"""API integration tests."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["app"] == "BidaBida"
    assert "checks" in data


def test_index(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "BidaBida" in response.text


def test_analyze_not_implemented(client: TestClient) -> None:
    response = client.post("/api/analyze", json={"document": {"text": "hello"}})
    assert response.status_code == 501


def test_rules(client: TestClient) -> None:
    response = client.get("/api/rules")
    assert response.status_code == 200
    assert response.json()["items"] == []
