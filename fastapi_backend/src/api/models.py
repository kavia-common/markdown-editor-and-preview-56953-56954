from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ParseMarkdownRequest(BaseModel):
    """Request payload for markdown parsing/rendering."""

    markdown: str = Field(
        ...,
        min_length=0,
        max_length=200_000,
        description="Raw markdown text to render for preview.",
    )


class ParseMarkdownResponse(BaseModel):
    """Response payload containing rendered HTML."""

    html: str = Field(..., description="Rendered HTML representation of the markdown input.")


class NoteSummary(BaseModel):
    """A light-weight representation of a note for list views."""

    id: str = Field(..., description="Stable note identifier.")
    title: str = Field(..., description="Note title, derived from first heading or first line.")
    updated_at: datetime = Field(..., description="Last updated timestamp (UTC).")


class NotesListResponse(BaseModel):
    """Response payload for list-notes endpoint."""

    notes: List[NoteSummary] = Field(..., description="List of known notes.")


class NoteDetail(BaseModel):
    """Full note payload returned when loading a single note."""

    id: str = Field(..., description="Stable note identifier.")
    title: str = Field(..., description="Note title, derived from first heading or first line.")
    markdown: str = Field(..., description="Stored markdown body.")
    updated_at: datetime = Field(..., description="Last updated timestamp (UTC).")


class ErrorResponse(BaseModel):
    """Standard API error response shape (used for documentation)."""

    message: str = Field(..., description="Human readable error message.")
    details: Optional[str] = Field(None, description="Optional additional details.")
