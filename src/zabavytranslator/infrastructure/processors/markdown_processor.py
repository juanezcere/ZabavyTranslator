"""Markdown document processor using marko's AST (REQ-005, TK-012).

Implements :class:`IDocumentProcessor`. Uses ``marko`` WITHOUT the GFM tables
extension so that tables are parsed as plain multiline RawText paragraphs, which
lets marko's ``MarkdownRenderer`` reproduce them byte-for-byte. Translatable
nodes are the inline ``RawText`` leaves; code blocks/spans, HTML, images, link
URLs and table content are preserved verbatim. Translation is applied by MUTATING
the AST leaf nodes and re-rendering losslessly, so no fragile string matching is
needed (REQ-005).
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

import marko
from marko import inline
from marko.md_renderer import MarkdownRenderer

from zabavytranslator.application.document_interface import IDocumentProcessor
from zabavytranslator.core.types import Language

logger = logging.getLogger(__name__)

_MARKO = marko.Markdown()

# Node type names whose whole subtree must be preserved verbatim (never translated).
_PRESERVED_NAMES = {
    "FencedCode",
    "CodeBlock",
    "CodeSpan",
    "HtmlBlock",
    "HtmlInline",
    "Image",
    "Strikethrough",
}


def _is_table_paragraph(paragraph: object) -> bool:
    """Detect a raw table paragraph (multiline text with pipe-delimited rows)."""
    lines: list[str] = []
    for child in getattr(paragraph, "children", []) or []:
        if isinstance(child, inline.RawText):
            lines.append(child.children)
        elif type(child).__name__ == "LineBreak":
            lines.append("\n")
    text = "".join(lines)
    split = text.splitlines()
    return len(split) >= 2 and all("|" in line for line in split)


def _iter_text_nodes(node: object, *, in_table: bool = False):
    """Yield translatable RawText nodes in document order (REQ-005).

    Descends the AST, skipping preserved subtrees (code, images, HTML, tables).
    ``in_table`` is True while inside a paragraph recognised as a raw table, so
    its cells are never translated.
    """
    name = type(node).__name__
    children = getattr(node, "children", None)

    if name == "RawText":
        if not in_table:
            yield node
        return
    if name in _PRESERVED_NAMES:
        return
    if children is None:
        return

    table_flag = in_table or _is_table_paragraph(node)
    if isinstance(children, (list, tuple)):
        for child in children:
            yield from _iter_text_nodes(child, in_table=table_flag)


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
        """Rebuild the document by mutating the AST leaves (REQ-005)."""
        del source_language, target_language  # not needed for reconstruction
        doc = _MARKO.parse(document)
        nodes = list(_iter_text_nodes(doc))
        if len(nodes) != len(translated_nodes):
            raise ValueError(
                "translated_nodes count must match extracted translatable nodes"
            )
        for node, translated in zip(nodes, translated_nodes, strict=True):
            node.children = translated
        return MarkdownRenderer().render(doc)