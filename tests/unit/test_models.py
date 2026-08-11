"""Unit tests for core/models.py (TK-004)."""

from pathlib import Path

import pytest

from zabavytranslator.core.models import TranslatedDocument, TranslationRequest, TranslationResult
from zabavytranslator.core.types import Language


class TestTranslationRequest:
    def test_valid_request(self) -> None:
        request = TranslationRequest(
            text="Hello",
            source_language=Language.ENGLISH,
            target_languages=(Language.SPANISH, Language.FRENCH),
        )
        assert request.text == "Hello"
        assert request.target_languages == (Language.SPANISH, Language.FRENCH)

    def test_empty_text_rejected(self) -> None:
        with pytest.raises(ValueError, match="must not be empty"):
            TranslationRequest(
                text="",
                source_language=Language.ENGLISH,
                target_languages=(Language.SPANISH,),
            )

    def test_no_target_rejected(self) -> None:
        with pytest.raises(ValueError, match="target language is required"):
            TranslationRequest(
                text="Hello",
                source_language=Language.ENGLISH,
                target_languages=(),
            )

    def test_auto_target_rejected(self) -> None:
        with pytest.raises(ValueError, match="cannot be a translation target"):
            TranslationRequest(
                text="Hello",
                source_language=Language.ENGLISH,
                target_languages=(Language.AUTO,),
            )

    def test_auto_source_allowed(self) -> None:
        request = TranslationRequest(
            text="Hola",
            source_language=Language.AUTO,
            target_languages=(Language.ENGLISH,),
        )
        assert request.source_language is Language.AUTO


class TestTranslationResult:
    def test_translations_mapping(self) -> None:
        result = TranslationResult(
            source_language=Language.ENGLISH,
            translations={Language.SPANISH: "Hola", Language.FRENCH: "Bonjour"},
        )
        assert result.translations[Language.SPANISH] == "Hola"
        assert len(result.translations) == 2

    def test_resolved_source_language(self) -> None:
        result = TranslationResult(
            source_language=Language.SPANISH,
            translations={Language.ENGLISH: "Hello"},
        )
        assert result.source_language is Language.SPANISH

    def test_translated_accessor(self) -> None:
        result = TranslationResult(
            source_language=Language.ENGLISH,
            translations={Language.SPANISH: "Hola"},
        )
        assert result.translated(Language.SPANISH) == "Hola"
        assert result.translated(Language.FRENCH) is None

    def test_immutability(self) -> None:
        result = TranslationResult(
            source_language=Language.ENGLISH,
            translations={Language.SPANISH: "Hola"},
        )
        with pytest.raises(AttributeError):
            result.source_language = Language.FRENCH  # type: ignore[misc]


class TestTranslatedDocument:
    def test_outputs_mapping(self) -> None:
        doc = TranslatedDocument(
            source_path=Path("/docs/manual.md"),
            source_language=Language.ENGLISH,
            outputs={Language.SPANISH: Path("/docs/manual_es.md")},
        )
        assert doc.source_path == Path("/docs/manual.md")
        assert doc.outputs[Language.SPANISH] == Path("/docs/manual_es.md")
