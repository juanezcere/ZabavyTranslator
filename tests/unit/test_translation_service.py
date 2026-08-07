"""Unit tests for services/translation_service.py (TK-014)."""

from pathlib import Path

import pytest

from zabavytranslator.application.document_interface import IDocumentProcessor
from zabavytranslator.application.translator_interface import ITranslatorProvider
from zabavytranslator.core.models import TranslationResult
from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.processors.markdown_processor import MarkdownProcessor
from zabavytranslator.services.translation_service import TranslationService

TEXT = "# Hello\n\nSome content here.\n"


class StubTranslator(ITranslatorProvider):
    """Stub that returns a fixed translation per target."""

    def __init__(self) -> None:
        self.translations: dict[Language, str] = {
            Language.SPANISH: "Hola",
            Language.FRENCH: "Bonjour",
        }
        self.calls: list[tuple[Language, Language]] = []

    def translate_batch(
        self,
        text: str,
        *,
        source_language: Language,
        target_languages: tuple[Language, ...],
    ) -> TranslationResult:
        self.calls.append((source_language, target_languages[0] if target_languages else Language.AUTO))
        resolved = source_language if source_language is not Language.AUTO else Language.SPANISH
        return TranslationResult(
            source_language=resolved,
            translations={t: self.translations.get(t, f"tr-{t.iso_code}") for t in target_languages},
        )


class FailingTranslator(ITranslatorProvider):
    def translate_batch(
        self,
        text: str,
        *,
        source_language: Language,
        target_languages: tuple[Language, ...],
    ) -> TranslationResult:
        return TranslationResult(
            source_language=source_language,
            translations={t: "" for t in target_languages},
        )


@pytest.fixture
def provider() -> StubTranslator:
    return StubTranslator()


@pytest.fixture
def processor() -> IDocumentProcessor:
    return MarkdownProcessor()


def tmp_doc(tmp_path: Path) -> Path:
    path = tmp_path / "manual.md"
    path.write_text(TEXT, encoding="utf-8")
    return path


def test_translate_document_into_multiple_languages(
    tmp_path: Path, provider: StubTranslator, processor: IDocumentProcessor
) -> None:
    src = tmp_path / "manual.md"
    src.write_text("# Hello", encoding="utf-8")
    service = TranslationService(provider, processor)
    result = service.translate_document(
        src, source_language=Language.ENGLISH, target_languages=(Language.SPANISH,)
    )
    assert result.source_language is Language.ENGLISH
    assert Language.SPANISH in result.outputs
    assert result.outputs[Language.SPANISH].name == "manual_es.md"
    assert result.outputs[Language.SPANISH].read_text(encoding="utf-8").strip() == "# Hola"


def test_resolves_auto_source_language(
    tmp_path: Path, provider: StubTranslator, processor: IDocumentProcessor
) -> None:
    src = tmp_path / "manual.md"
    src.write_text("# El título", encoding="utf-8")
    service = TranslationService(provider, processor)
    result = service.translate_document(
        src, source_language=Language.AUTO, target_languages=(Language.FRENCH,)
    )
    assert result.source_language in {Language.SPANISH, Language.FRENCH,
                                       Language.ENGLISH}


class PartiallyFailingTranslator(ITranslatorProvider):
    def translate_batch(
        self,
        text: str,
        *,
        source_language: Language,
        target_languages: tuple[Language, ...],
    ) -> TranslationResult:
        translations: dict[Language, str] = {}
        for target in target_languages:
            if target is Language.SPANISH:
                raise RuntimeError("inference down")
            translations[target] = f"tr-{target.iso_code}"
        return TranslationResult(source_language=source_language, translations=translations)


def test_failure_in_one_target_still_creates_others(
    tmp_path: Path, processor: IDocumentProcessor
) -> None:
    src = tmp_path / "manual.md"
    src.write_text("# Hello", encoding="utf-8")
    service = TranslationService(PartiallyFailingTranslator(), processor)
    result = service.translate_document(
        src, source_language=Language.ENGLISH, target_languages=(Language.SPANISH, Language.FRENCH)
    )
    assert Language.FRENCH in result.outputs
    assert Language.SPANISH not in result.outputs


def test_output_for_each_target_language(tmp_path: Path) -> None:
    src = tmp_path / "manual.md"
    src.write_text("# Hello", encoding="utf-8")
    provider = StubTranslator()
    service = TranslationService(provider, MarkdownProcessor())
    result = service.translate_document(
        src, source_language=Language.ENGLISH, target_languages=(Language.SPANISH, Language.FRENCH)
    )
    assert set(result.outputs) == {Language.SPANISH, Language.FRENCH}


def test_skips_target_that_matches_source(tmp_path: Path) -> None:
    src = tmp_path / "manual.md"
    src.write_text("# Hello", encoding="utf-8")
    provider = StubTranslator()
    service = TranslationService(provider, MarkdownProcessor())
    result = service.translate_document(
        src,
        source_language=Language.ENGLISH,
        target_languages=(Language.ENGLISH, Language.SPANISH, Language.FRENCH),
    )
    assert Language.ENGLISH not in result.outputs
    assert set(result.outputs) == {Language.SPANISH, Language.FRENCH}
    assert all(target is not Language.ENGLISH for _, target in provider.calls)


def test_translate_document_into_output_dir(tmp_path: Path) -> None:
    src = tmp_path / "manual.md"
    src.write_text("# Hello", encoding="utf-8")
    out_dir = tmp_path / "out"
    service = TranslationService(StubTranslator(), MarkdownProcessor())
    result = service.translate_document(
        src,
        source_language=Language.ENGLISH,
        target_languages=(Language.SPANISH,),
        output_dir=out_dir,
    )
    assert Language.SPANISH in result.outputs
    assert result.outputs[Language.SPANISH] == out_dir / "manual_es.md"
    assert result.outputs[Language.SPANISH].exists()