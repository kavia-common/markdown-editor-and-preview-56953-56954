from __future__ import annotations

import os
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.markdown_render import render_markdown_to_html
from src.api.models import (
    ErrorResponse,
    NoteDetail,
    NotesListResponse,
    ParseMarkdownRequest,
    ParseMarkdownResponse,
)
from src.api.notes_store import InMemoryNotesStore

openapi_tags = [
    {
        "name": "Health",
        "description": "Health and service metadata endpoints.",
    },
    {
        "name": "Markdown",
        "description": "Markdown parsing/rendering endpoints for the live preview.",
    },
    {
        "name": "Notes",
        "description": "In-memory notes endpoints (list + load).",
    },
]

app = FastAPI(
    title="Markdown Editor Backend",
    description=(
        "FastAPI backend that renders markdown for preview and serves an in-memory notes list.\n\n"
        "Intended to be used by the React split-screen markdown editor frontend."
    ),
    version="1.0.0",
    openapi_tags=openapi_tags,
)

# In-memory store (process-local)
_notes_store = InMemoryNotesStore()
_notes_store.seed_defaults()


def _get_frontend_origin() -> Optional[str]:
    """
    Determine the expected frontend origin.

    We prefer REACT_APP_FRONTEND_URL when present (it's provided in the container env list).
    This allows us to be strict in production, while still allowing dev overrides.
    """
    raw = os.getenv("REACT_APP_FRONTEND_URL", "").strip()
    return raw.rstrip("/") if raw else None


frontend_origin = _get_frontend_origin()
allow_origins = ["*"] if frontend_origin is None else [frontend_origin]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_, exc: HTTPException):
    """Return a consistent JSON error payload for documented endpoints."""
    # FastAPI default uses {"detail": ...}. Frontend client reads detail or message.
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": "Request failed", "details": str(exc.detail)},
    )


@app.get(
    "/",
    tags=["Health"],
    summary="Health check",
    description="Basic health check endpoint.",
    operation_id="health_check",
)
def health_check() -> Dict[str, str]:
    """
    Health check endpoint.

    Returns:
        A small JSON payload indicating service availability.
    """
    return {"message": "Healthy"}


@app.get(
    "/docs/usage",
    tags=["Health"],
    summary="API usage notes",
    description="Human-friendly notes about how the frontend is expected to call this API.",
    operation_id="docs_usage",
    response_model=Dict[str, Any],
)
def docs_usage() -> Dict[str, Any]:
    """
    API usage documentation endpoint.

    This endpoint exists to make it easy to discover expected payload shapes while developing
    without having to rely solely on Swagger UI.

    Returns:
        A JSON object describing expected endpoints and payload shapes.
    """
    return {
        "endpoints": {
            "POST /parse_markdown": {
                "body": {"markdown": "# Title"},
                "returns": {"html": "<div>...</div>"},
            },
            "GET /notes": {
                "returns": {
                    "notes": [{"id": "welcome", "title": "Welcome", "updated_at": "..."}]
                }
            },
            "GET /notes/{id}": {
                "returns": {
                    "id": "welcome",
                    "title": "Welcome",
                    "markdown": "...",
                    "updated_at": "...",
                }
            },
        },
        "cors": {"allow_origins": allow_origins},
    }


@app.post(
    "/parse_markdown",
    tags=["Markdown"],
    summary="Parse/render markdown",
    description="Render markdown to HTML for the live preview pane.",
    operation_id="parse_markdown",
    response_model=ParseMarkdownResponse,
    responses={400: {"model": ErrorResponse}},
)
def parse_markdown(payload: ParseMarkdownRequest) -> ParseMarkdownResponse:
    """
    Render markdown into HTML.

    Parameters:
        payload: JSON body with a `markdown` string.

    Returns:
        ParseMarkdownResponse with `html` containing rendered HTML.
    """
    try:
        html = render_markdown_to_html(payload.markdown)
    except Exception as e:  # pragma: no cover
        # Defensive: markdown rendering should not fail; if it does, return a safe error.
        raise HTTPException(status_code=400, detail=f"Failed to render markdown: {e}") from e
    return ParseMarkdownResponse(html=html)


@app.get(
    "/notes",
    tags=["Notes"],
    summary="List notes",
    description="Return list of in-memory notes (id, title, updated_at).",
    operation_id="list_notes",
    response_model=NotesListResponse,
)
def list_notes() -> NotesListResponse:
    """
    List saved notes.

    Returns:
        NotesListResponse with `notes` sorted by most-recently updated first.
    """
    return NotesListResponse(notes=_notes_store.list_notes())


@app.get(
    "/notes/{note_id}",
    tags=["Notes"],
    summary="Load a note",
    description="Load a single note by id (returns markdown).",
    operation_id="get_note",
    response_model=NoteDetail,
    responses={404: {"model": ErrorResponse}},
)
def get_note(
    note_id: str = Path(..., min_length=1, max_length=200, description="Note identifier to load."),
) -> NoteDetail:
    """
    Load a single note by id.

    Parameters:
        note_id: The note identifier.

    Returns:
        Full note payload including `markdown`.

    Raises:
        HTTPException(404): If note is not found.
    """
    note = _notes_store.get_note(note_id)
    if note is None:
        raise HTTPException(status_code=404, detail=f"Note '{note_id}' not found")
    return note
