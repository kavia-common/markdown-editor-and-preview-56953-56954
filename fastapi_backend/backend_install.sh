#!/usr/bin/env bash
set -euo pipefail

# Install backend dependencies into a local venv.
# Intended for preview/local dev usage.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="${ROOT_DIR}/markdown-editor-and-preview-56953-56954/fastapi_backend"

cd "${BACKEND_DIR}"

if [[ ! -d "venv" ]]; then
  echo "[backend] Creating venv..."
  python3 -m venv venv
fi

# shellcheck disable=SC1091
source venv/bin/activate

echo "[backend] Installing requirements..."
pip install -r requirements.txt

echo "[backend] Done."
" > /dev/null
