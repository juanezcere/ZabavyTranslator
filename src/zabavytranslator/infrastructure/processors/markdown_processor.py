"""Markdown document processor using marko's AST (REQ-005, TK-012).

Implements :class:`IDocumentProcessor` with the ``marko`` library (GFM
extension). Only plain-text (RawText) nodes are considered translatable; code
blocks, images, inline code, HTML, and table cells are preserved verbatim. Link
destinations/URLs are kept intact — only the visible label is translated.

``rebuild`` reconstructs by replacing each translatable segment in the *original*
document string (in order), which guarantees that all untouched markup, spacing,
tables, and URLs are preserved byte-for-byte (REQ-005).
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

import marko

from zabavytranslator.application.document_interface import IDocumentProcessor
from zabavytranslator.core.types import Language

logger = logging.getLogger(__name__)

# Node type names whose whole subtree must be preserved verbatim (never translated).
_PRESERVED_NAMES = {
    "FencedCode",
    "CodeBlock",
    "HtmlBlock",
    "CodeSpan",
    "HtmlInline",
    "Image",
    "Table",
    "TableRow",
    "TableCell",
    "Strikethrough",
}

_MARKO = marko.Markdown(extensions=["gfm"])


def _iter_text_nodes(node: object):
    """Yield translatable RawText nodes in document order (REQ-005)."""
    name = type(node).__name__
    children = getattr(node, "children", None)

    if name == "RawText":
        yield node
        return
    if name in _PRESERVED_NAMES:
        return
    if children is None:
        return
    if isinstance(children, (list, tuple)):
        for child in children:
            yield from _iter_text_nodes(child)


class MarkdownProcessor(IDocumentProcessor):
    """Translates only the plain-text nodes of a Markdown document."""

    def extract_translatable(self, document: str) -> list[str]:
        """Return the translatable plain-text segments (REQ-005)."""
        doc = _MARKO.parse(document)
        return [node.children for node in _iter_text_nodes(doc)]

    def rebuild(
        self,
        document: str,
        translated_nodes: Sequence[str],
        source_language: Language,
        target_language: Language,
    ) -> str:
        """Rebuild the document, replacing translated text in place (REQ-005).

        Each translatable segment is replaced as it occurs in the original
        document, so non-translated markup (code, tables, URLs, images) is kept
        byte-for-byte identical.
        """
        del source_language, target_language  # not needed for reconstruction
        doc = _MARKO.parse(document)

        original_nodes = list(_iter_text_nodes(doc))
        if len(original_nodes) != len(translated_nodes):
            raise ValueError(
                "translated_nodes count must match extracted translatable nodes"
            )

        result = document
        cursor = 0
        for node, translated in zip(original_nodes, translated_nodes, strict=True):
            segment = node.children
            index = result.find(segment, cursor)
            if index == -1:
                raise ValueError(f"Could not locate segment {segment!r} in document")
            result = result[:index] + translated + result[index + len(segment) :]
            cursor = index + len(translated)

        return result