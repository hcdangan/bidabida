"""API integration tests."""

from __future__ import annotations

import pytest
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


def test_analyze_needs_a_model_provider(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.agent import factory
    from app.api.routes import analyze as analyze_route

    settings = analyze_route.get_config().model_copy(
        update={"longcat_api_key": None, "deepseek_api_key": None}
    )
    monkeypatch.setattr(analyze_route, "get_config", lambda: settings)
    factory.reset_planner()
    try:
        response = client.post("/api/analyze", json={"document": {"text": "hello"}})
    finally:
        factory.reset_planner()

    assert response.status_code == 503
    assert "LONGCAT_API_KEY" in response.json()["detail"]


def test_rules(client: TestClient) -> None:
    response = client.get("/api/rules")
    assert response.status_code == 200
    assert response.json()["items"] == []
