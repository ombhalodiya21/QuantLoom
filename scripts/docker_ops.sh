#!/usr/bin/env bash
# Cross-platform QuantLoom Docker & Ops Toolkit
set -euo pipefail

CMD="${1:-help}"
PROD_COMPOSE=(docker compose -f docker-compose.prod.yml)
DEV_COMPOSE=(docker compose -f docker-compose.yml)

case "$CMD" in
  dev)
    "${DEV_COMPOSE[@]}" up --build
    ;;
  prod-up)
    "${PROD_COMPOSE[@]}" up -d --build
    ;;
  prod-down)
    "${PROD_COMPOSE[@]}" down
    ;;
  prod-pull)
    "${PROD_COMPOSE[@]}" pull
    "${PROD_COMPOSE[@]}" up -d --remove-orphans
    ;;
  logs)
    "${PROD_COMPOSE[@]}" logs -f --timestamps
    ;;
  test)
    echo "[QuantLoom] Running backend tests in disposable Python 3.11 container..."
    docker run --rm -v "$(pwd)/backend:/work" -w /work python:3.11.11-slim bash -c \
      "pip install -q -r requirements.txt && ruff check . && pytest -v"
    echo "[QuantLoom] Running frontend checks in disposable Node 20 container..."
    docker run --rm -v "$(pwd)/frontend:/work" -w /work node:20.18.1-alpine sh -c \
      "npm ci --no-audit --no-fund && npm run type-check && npm run lint && npm run build"
    ;;
  preflight)
    python3 scripts/preflight_check.py "${@:2}"
    ;;
  backup)
    bash scripts/backup_db.sh
    ;;
  restore)
    SNAPSHOT="${2:-}"
    if [[ -z "$SNAPSHOT" || ! -f "$SNAPSHOT" ]]; then
      echo "Usage: ./scripts/docker_ops.sh restore ./backups/<snapshot>.gz"
      exit 1
    fi
    if [[ "$SNAPSHOT" == *.sql.gz ]]; then
      if [[ -z "${DATABASE_URL:-}" ]]; then
        echo "ERROR: DATABASE_URL is required to restore PostgreSQL snapshot."
        exit 1
      fi
      gunzip -c "$SNAPSHOT" | psql "$DATABASE_URL"
    else
      TARGET_DB="${SQLITE_DB_PATH:-./backend/quantloom_paper.db}"
      gunzip -c "$SNAPSHOT" > "${TARGET_DB}.restoring"
      mv -f "${TARGET_DB}.restoring" "$TARGET_DB"
    fi
    echo "[QuantLoom] Restored snapshot from $SNAPSHOT"
    ;;
  clean)
    docker image prune -f
    docker builder prune -f
    ;;
  *)
    echo "Usage: ./scripts/docker_ops.sh {dev|prod-up|prod-down|prod-pull|logs|test|preflight|backup|restore <file>|clean}"
    exit 1
    ;;
esac
