"""Shared pytest fixtures."""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session", autouse=True)
def _test_env(tmp_path_factory: pytest.TempPathFactory):
    tmp = tmp_path_factory.mktemp("bidabida-data")
    os.environ["DATA_DIR"] = str(tmp)
    os.environ["CACHE_DIR"] = str(tmp / "cache")
    os.environ["APP_ENV"] = "development"
    os.environ["SECRET_KEY"] = "test-secret-key"
    yield


@pytest.fixture()
def client() -> TestClient:
    from app.main import create_app

    return TestClient(create_app())
