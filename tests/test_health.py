"""Health endpoint tests."""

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
