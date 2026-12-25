#!/usr/bin/env bash
set -euo pipefail
HOST="${1:-alibaba-swas}"
ssh "$HOST" 'set -e; cd /opt/bidabida; git pull --ff-only; docker compose pull; docker compose up -d --build; docker compose ps'
