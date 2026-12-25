#!/usr/bin/env bash
set -euo pipefail
HOST="${1:-127.0.0.1}"
PORT="${2:-8000}"
curl -fsS "http://${HOST}:${PORT}/health"
