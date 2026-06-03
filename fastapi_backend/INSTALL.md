# FastAPI backend installation

This backend is designed to install from **public PyPI** by default.

## Quick start (recommended)

From `markdown-editor-and-preview-56953-56954/fastapi_backend`:

```bash
./backend_install.sh
./backend_run.sh
```

## If `pip install` fails with a CodeArtifact (AWS) index 401

If you see output like:

- `Looking in indexes: https://...codeartifact.../simple/`
- `WARNING: 401 Error, Credentials not correct ...`
- `Could not find a version that satisfies the requirement annotated-types==...`

…it usually means your machine has pip configured to use a **private index** (often via
`pip.conf`/`pip.ini` or environment variables like `PIP_INDEX_URL`) and pip is **not**
using public PyPI.

### One-shot install using public PyPI

```bash
python -m pip install \
  --index-url https://pypi.org/simple \
  --trusted-host pypi.org \
  --trusted-host files.pythonhosted.org \
  -r requirements.txt
```

### Common places private index configuration comes from

- Environment variables:
  - `PIP_INDEX_URL`
  - `PIP_EXTRA_INDEX_URL`
- Pip config files:
  - Linux/macOS: `~/.config/pip/pip.conf`, `~/.pip/pip.conf`
  - Windows: `%APPDATA%\pip\pip.ini`

### Using CodeArtifact on purpose (optional)

If your organization requires a private mirror, you can still use it, but you must ensure:
- credentials are valid
- the index contains (or proxies) public PyPI packages

Refer to your organization’s CodeArtifact login instructions, then run:

```bash
pip install -r requirements.txt
```
