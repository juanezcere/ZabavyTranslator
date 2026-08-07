"""Application-layer orchestration (REQ-001, REQ-003, REQ-004, REQ-006, TK-014).

`TranslationService` wires together an :class:`ITranslatorProvider`, an
:class:`IDocumentProcessor` and the file I/O helpers. It performs the full
document translation flow: read → extract → translate (multi-target, isolated
per language) → rebuild → persist. The layer depends only on the abstractions
from ``application/``, never on concrete infra imports (DIP).
"""

from __future__ import annotations

import logging
from pathlib import Path

from zabavytranslator.application.document_interface import IDocumentProcessor
from zabavytranslator.application.translator_interface import ITranslatorProvider
from zabavytranslator.core.models import TranslatedDocument, TranslationRequest
from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.processors.file_io import (
    output_path_for,
    read_document,
    write_document,
)

logger = logging.getLogger(__name__)


class TranslationService:
    """Coordinates document translation end to end."""

    def __init__(
        self,
        provider: ITranslatorProvider,
        processor: IDocumentProcessor,
    ) -> None:
        self._provider = provider
        self._processor = processor

    def translate_document(
        self,
        source_path: Path,
        *,
        source_language: Language,
        target_languages: tuple[Language, ...],
        output_dir: Path | None = None,
    ) -> TranslatedDocument:
        """Translate a Markdown document into multiple languages (REQ-003).

        Args:
            source_path: Input document path.
            source_language: Source language or ``Language.AUTO``.
            target_languages: Destination languages (each must differ from AUTO).
            output_dir: Optional destination directory for the translated files.
                When ``None``, outputs are written next to ``source_path``. The
                directory is created if it does not exist.

        Returns:
            A :class:`TranslationResult` mapping each target to its output path.

        Raises:
            DocumentProcessError: If the document cannot be read or written.
        """
        content = read_document(source_path)
        text_nodes = self._processor.extract_translatable(content)
        logger.info(
            "Translating %s (%s) into %s",
            source_path,
            source_language,
            ", ".join(lang.iso_code for lang in target_languages),
        )

        request = TranslationRequest(
            text="\n".join(text_nodes),
            source_language=source_language,
            target_languages=target_languages,
        )
        # Resolve source language before translating (REQ-004).
        resolved_source = self._resolve_source(request)

        outputs: dict[Language, Path] = {}
        for target in target_languages:
            if target is resolved_source:
                logger.info("Skipping %s: already the source language", target)
                continue
            try:
                translated_nodes = self._translate_nodes(text_nodes, resolved_source, target)
                rebuilt = self._processor.rebuild(
                    content,
                    translated_nodes,
                    resolved_source,
                    target,
                )
                out_path = output_path_for(source_path, target, output_dir)
                write_document(out_path, rebuilt)
                outputs[target] = out_path
                logger.info("Created translated file %s", out_path)
            except Exception:
                logger.exception("Failed to translate document to %s", target)
                continue

        return TranslatedDocument(
            source_path=source_path,
            source_language=resolved_source,
            outputs=outputs,
        )

    def _resolve_source(self, request: TranslationRequest) -> Language:
        """Resolve the effective source language (REQ-004)."""
        if request.source_language is not Language.AUTO:
            return request.source_language
        return self._provider.translate_batch(
            request.text,
            source_language=Language.AUTO,
            target_languages=(),  # detection only; no output produced
        ).source_language

    def _translate_nodes(
        self,
        text_nodes: list[str],
        source: Language,
        target: Language,
    ) -> list[str]:
        """Translate every text node into a target language.

        Each node is translated individually so the translated node count always
        matches the extracted count (REQ-005). Failing nodes fall back to their
        original text so the document can still be rebuilt.
        """
        translated: list[str] = []
        for node in text_nodes:
            if not node.strip():
                translated.append(node)
                continue
            request = TranslationRequest(
                text=node,
                source_language=source,
                target_languages=(target,),
            )
            result = self._provider.translate_batch(
                request.text,
                source_language=source,
                target_languages=(target,),
            )
            translated.append(result.translations.get(target, node))
        return translated