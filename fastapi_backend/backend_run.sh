#!/usr/bin/env bash
set -euo pipefail

# Run the FastAPI backend (uvicorn) for preview/local dev.
# By default, binds to 0.0.0.0:3001 and enables reload.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="${ROOT_DIR}/markdown-editor-and-preview-56953-56954/fastapi_backend"

cd "${BACKEND_DIR}"

if [[ ! -d "venv" ]]; then
  echo "[backend] venv not found. Run ./scripts/backend_install.sh first."
  exit 1
fi

# shellcheck disable=SC1091
source venv/bin/activate

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-3001}"

echo "[backend] Starting uvicorn on ${HOST}:${PORT} ..."
exec uvicorn src.api.main:app --host "${HOST}" --port "${PORT}" --reload
