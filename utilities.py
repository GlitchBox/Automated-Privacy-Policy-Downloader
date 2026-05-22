from bs4 import BeautifulSoup
from bs4.element import NavigableString
import re
from typing import Optional, Tuple

def html_to_plain_text(html: str) -> str:
    """
    Convert HTML to human-friendly plain text (no tags).

    Block elements (e.g. p, div, h1, li) are separated by newlines.
    Extra whitespace is collapsed so the result is easy to read.

    Args:
        html: HTML string (e.g. from download_privacy_policy).

    Returns:
        Plain text with no HTML tags.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Remove script and style elements
    for tag in soup(["script", "style"]):
        tag.decompose()

    # Block-level elements: insert newline after these. All other tags: space after.
    BLOCK_TAGS = {
        "p", "div", "h1", "h2", "h3", "h4", "h5", "h6",
        "ul", "ol", "li", "table", "thead", "tbody", "tr", "td", "th",
        "section", "article", "header", "footer", "nav", "aside",
        "blockquote", "pre", "hr", "br", "dl", "dt", "dd",
    }
    NO_SEP_TAGS = {"script", "style", "html", "body"}  # no separator after these

    segments = []

    def traverse(node):
        # Depth-first: emit text for each NavigableString; after visiting a tag's
        # children, append newline (block tag) or space (inline). Skip script/style
        # and no separator for root/html/body.
        if isinstance(node, NavigableString):
            segments.append(node)
            return
        if not hasattr(node, "name") or node.name in ("script", "style"):
            return
        for child in node.children:
            traverse(child)
        # After this tag: newline if block, space if inline (skip root and no-sep tags)
        if node.parent is None or node.name in NO_SEP_TAGS:
            return
        if node.name in BLOCK_TAGS:
            segments.append("\n")
        else:
            segments.append(" ")

    traverse(soup)

    text = "".join(segments)
    lines = (line.strip() for line in text.splitlines())
    output_lines = []
    for line in lines:
        if not line:
            continue
        phrases = [phrase.strip() for phrase in re.split(r"\s{2,}", line) if phrase.strip()]
        output_lines.append(" ".join(phrases))
    return "\n".join(output_lines)

def read_row_urls(
    row: dict, current_url_column: str, past_url_column: str
) -> Tuple[Optional[str], Optional[str]]:
    current_url = (row.get(current_url_column) or "").strip()
    past_url = (row.get(past_url_column) or "").strip()
    return (current_url or None, past_url or None)