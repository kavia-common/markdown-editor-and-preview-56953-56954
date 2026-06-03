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
#
# Some developer machines have pip configured globally (pip.conf/pip.ini or env vars like
# PIP_INDEX_URL/PIP_EXTRA_INDEX_URL) to use a private index (e.g., AWS CodeArtifact).
# That breaks installs for this repo in normal environments (401 / missing packages).
# Force public PyPI by default so `./backend_install.sh` is reproducible.
#
# If you *intend* to use a private index, run pip manually without these flags or set your
# own index settings explicitly.
pip install \
  --index-url https://pypi.org/simple \
  --trusted-host pypi.org \
  --trusted-host files.pythonhosted.org \
  -r requirements.txt

echo "[backend] Done."
" > /dev/null
