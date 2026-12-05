#!/usr/bin/env bash
# Safe automated SQLite/PostgreSQL snapshot script with 7-day rolling retention
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-./backups}"
RETENTION_DAYS="${RETENTION_DAYS:-7}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$BACKUP_DIR"

if [[ -n "${DATABASE_URL:-}" && "${DATABASE_URL}" == postgresql* ]]; then
  OUT_FILE="${BACKUP_DIR}/quantloom_pg_${STAMP}.sql.gz"
  pg_dump "${DATABASE_URL}" | gzip > "${OUT_FILE}"
  echo "[QuantLoom] PostgreSQL backup written to ${OUT_FILE}"
else
  DB_PATH="${SQLITE_DB_PATH:-./backend/quantloom_paper.db}"
  if [[ ! -f "${DB_PATH}" ]]; then
    echo "[QuantLoom] SQLite database not found at ${DB_PATH}; skipping snapshot."
    exit 0
  fi
  RAW_COPY="${BACKUP_DIR}/quantloom_sqlite_${STAMP}.db"
  if command -v sqlite3 >/dev/null 2>&1; then
    sqlite3 "${DB_PATH}" ".backup '${RAW_COPY}'"
  else
    python3 -c "import sqlite3, sys; src=sqlite3.connect(sys.argv[1]); dst=sqlite3.connect(sys.argv[2]); src.backup(dst); dst.close(); src.close()" "${DB_PATH}" "${RAW_COPY}"
  fi
  gzip -f "${RAW_COPY}"
  echo "[QuantLoom] SQLite hot backup written to ${RAW_COPY}.gz"
fi

# Enforce 7-day rolling retention
find "${BACKUP_DIR}" -type f -name "quantloom_*.gz" -mtime +"${RETENTION_DAYS}" -delete
echo "[QuantLoom] Retention cleanup complete (>${RETENTION_DAYS} days pruned)."
