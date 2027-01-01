"""Live-server end-to-end checks."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
import pytest

pytestmark = pytest.mark.e2e

ROOT = Path(__file__).resolve().parents[2]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def test_live_server() -> None:
    port = _free_port()
    env = os.environ.copy()
    env["DATA_DIR"] = tempfile.mkdtemp(prefix="bidabida-e2e-")
    env["CACHE_DIR"] = os.path.join(env["DATA_DIR"], "cache")
    env["APP_ENV"] = "development"
    env["SECRET_KEY"] = "e2e-secret-key"
    env.pop("LONGCAT_API_KEY", None)
    env.pop("DEEPSEEK_API_KEY", None)

    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    base = f"http://127.0.0.1:{port}"
    try:
        response = None
        for _ in range(60):
            try:
                response = httpx.get(f"{base}/health", timeout=1.0)
                if response.status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.5)
        assert response is not None and response.status_code == 200
        assert response.json()["status"] == "ok"

        index = httpx.get(f"{base}/", timeout=5.0)
        assert index.status_code == 200
        assert "BidaBida" in index.text

        analyze = httpx.post(
            f"{base}/api/analyze", json={"document": {"text": "hello"}}, timeout=5.0
        )
        # no model provider is configured in the e2e run, so the workflow is unavailable
        assert analyze.status_code == 503

        rules = httpx.get(f"{base}/api/rules", timeout=5.0)
        assert rules.status_code == 200
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
