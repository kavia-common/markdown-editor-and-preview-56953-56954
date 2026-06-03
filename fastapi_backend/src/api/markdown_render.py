from __future__ import annotations

from markdown_it import MarkdownIt
from pygments.formatters import HtmlFormatter


def _build_markdown_renderer() -> MarkdownIt:
    """
    Configure markdown-it renderer.

    We keep it intentionally simple and predictable:
    - CommonMark baseline
    - Fenced code blocks enabled
    - Syntax highlighting via pygments (already in dependencies).
    """
    md = MarkdownIt("commonmark", {"html": False, "linkify": True, "typographer": True})
    # Enable table/strikethrough if needed in the future; keep minimal for now.
    return md


_MD = _build_markdown_renderer()


# PUBLIC_INTERFACE
def render_markdown_to_html(markdown: str) -> str:
    """Render markdown text to HTML suitable for displaying in the React preview pane."""
    body_html = _MD.render(markdown or "")

    # Provide pygments CSS so highlighted code renders nicely.
    pygments_css = HtmlFormatter().get_style_defs(".highlight")
    return (
        "<style>"
        + pygments_css
        + "</style>"
        + '<div class="markdown-preview">'
        + body_html
        + "</div>"
    )
