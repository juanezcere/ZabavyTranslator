"""Unit tests for application contracts (TK-006, TK-007)."""

from abc import ABCMeta

import pytest

from zabavytranslator.application.document_interface import IDocumentProcessor
from zabavytranslator.application.translator_interface import ITranslatorProvider
from zabavytranslator.core.models import TranslationResult
from zabavytranslator.core.types import Language


def test_translator_provider_is_abstract() -> None:
    assert isinstance(ITranslatorProvider, ABCMeta)
    with pytest.raises(TypeError):
        ITranslatorProvider()  # type: ignore[abstract]

def test_translator_provider_has_abstract_translate_batch() -> None:
    assert "translate_batch" in ITranslatorProvider.__abstractmethods__


def test_document_processor_is_abstract() -> None:
    assert isinstance(IDocumentProcessor, ABCMeta)
    with pytest.raises(TypeError):
        IDocumentProcessor()  # type: ignore[abstract]

def test_document_processor_has_abstract_methods() -> None:
    assert "extract_translatable" in IDocumentProcessor.__abstractmethods__
    assert "rebuild" in IDocumentProcessor.__abstractmethods__


class StubTranslator(ITranslatorProvider):
    """Minimal valid implementation to prove substitutability (LSP)."""

    def __init__(self, fixed: str = "translated") -> None:
        self.fixed = fixed

    def translate_batch(
        self,
        text: str,
        *,
        source_language: Language,
        target_languages: tuple[Language, ...],
    ) -> TranslationResult:
        return TranslationResult(
            source_language=source_language,
            translations={lang: self.fixed for lang in target_languages},
        )


def test_translator_impl_is_substitutable() -> None:
    provider: ITranslatorProvider = StubTranslator()
    result = provider.translate_batch(
        "Hello",
        source_language=Language.ENGLISH,
        target_languages=(Language.SPANISH, Language.FRENCH),
    )
    assert len(result.translations) == 2
    assert result.translations[Language.SPANISH] == "translated"