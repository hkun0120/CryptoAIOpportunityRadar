#!/usr/bin/env bash
set -euo pipefail

: "${RADAR_SERVER:?Set RADAR_SERVER, for example user@1.2.3.4}"
RADAR_SERVER_PATH="${RADAR_SERVER_PATH:-/opt/crypto-ai-opportunity-radar}"

ssh "$RADAR_SERVER" "mkdir -p '$RADAR_SERVER_PATH'"

rsync -az \
  --exclude '.git' \
  --exclude '.venv' \
  --exclude '__pycache__' \
  --exclude '.pytest_cache' \
  --exclude 'reports' \
  --exclude 'logs' \
  --exclude '.env' \
  --exclude 'config.yaml' \
  ./ "$RADAR_SERVER:$RADAR_SERVER_PATH/"

ssh "$RADAR_SERVER" "cd '$RADAR_SERVER_PATH' && \
  test -f .env || cp .env.example .env && \
  test -f config.yaml || cp config.example.yaml config.yaml && \
  mkdir -p reports logs data && \
  docker compose -f ops/docker-compose.yml build && \
  docker compose -f ops/docker-compose.yml up -d scheduler"

echo "Deployed to $RADAR_SERVER:$RADAR_SERVER_PATH"
