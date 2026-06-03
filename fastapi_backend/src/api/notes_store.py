from __future__ import annotations

import re
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List, Optional

from src.api.models import NoteDetail, NoteSummary


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _derive_title(markdown: str) -> str:
    """
    Derive a note title from markdown content.

    Preference order:
    1) First markdown heading line (strip leading # and whitespace)
    2) First non-empty line (trimmed)
    3) Fallback: "Untitled"
    """
    # First heading like: "# Title"
    for line in markdown.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            # Remove leading hashes and surrounding whitespace
            title = re.sub(r"^#+\s*", "", stripped).strip()
            return title or "Untitled"
        # First non-empty line
        return stripped[:80]
    return "Untitled"


@dataclass(frozen=True)
class _StoredNote:
    id: str
    markdown: str
    updated_at: datetime


class InMemoryNotesStore:
    """Thread-safe in-memory notes store (process-local, non-persistent)."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._notes: Dict[str, _StoredNote] = {}

    def seed_defaults(self) -> None:
        """Seed a couple of default notes on startup (idempotent)."""
        with self._lock:
            if self._notes:
                return

            now = _utcnow()
            defaults = {
                "welcome": (
                    "# Welcome\n\n"
                    "Type markdown on the left to see a live preview on the right."
                ),
                "syntax": (
                    "# Markdown syntax\n\n"
                    "- **Bold**\n"
                    "- _Italic_\n"
                    "- `Code`\n\n"
                    "```js\n"
                    "console.log('Hello');\n"
                    "```"
                ),
            }
            for note_id, md in defaults.items():
                self._notes[note_id] = _StoredNote(id=note_id, markdown=md, updated_at=now)

    def list_notes(self) -> List[NoteSummary]:
        """List notes (most recently updated first)."""
        with self._lock:
            notes = list(self._notes.values())
        notes.sort(key=lambda n: n.updated_at, reverse=True)

        return [
            NoteSummary(
                id=n.id,
                title=_derive_title(n.markdown),
                updated_at=n.updated_at,
            )
            for n in notes
        ]

    def get_note(self, note_id: str) -> Optional[NoteDetail]:
        """Get a single note by id."""
        with self._lock:
            note = self._notes.get(note_id)
        if note is None:
            return None
        return NoteDetail(
            id=note.id,
            title=_derive_title(note.markdown),
            markdown=note.markdown,
            updated_at=note.updated_at,
        )
