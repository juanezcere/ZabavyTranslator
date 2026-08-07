"""Document processor contract (REQ-001, REQ-005).

Defines the abstraction for parsing documents, translating only their plain-text
nodes, and rebuilding them without losing markup. Implementations live in
``infrastructure/processors`` (e.g. `MarkdownProcessor`).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from zabavytranslator.core.types import Language


class IDocumentProcessor(ABC):
    """Contract for AST-based document processors.

    New document formats are added by implementing this interface without
    touching existing code (Open/Closed Principle, REQ-005).
    """

    @abstractmethod
    def extract_translatable(self, document: str) -> list[str]:
        """Return the plain-text nodes that can be translated.

        Code blocks, tables, images and link URLs must be excluded (REQ-005).

        Args:
            document: Raw document content.

        Returns:
            The ordered list of translatable plain-text segments.
        """

    @abstractmethod
    def rebuild(
        self,
        document: str,
        translated_nodes: list[str],
        source_language: Language,
        target_language: Language,
    ) -> str:
        """Rebuild the document with translated text nodes (REQ-005).

        Args:
            document: The original document content.
            translated_nodes: Translated text segments in the same order returned
                by :meth:`extract_translatable`.
            source_language: The resolved source language.
            target_language: The language the segments were translated to.

        Returns:
            The reconstructed document preserving the original markup exactly.
        """