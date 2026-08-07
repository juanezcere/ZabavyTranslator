"""Integration tests for the real NLLB translation pipeline on CPU (REQ-002, REQ-003, TK-011).

These tests download the model on first run (network needed once) and may be
slow. They are skipped when the model cannot be loaded, so unit runs stay fast.
"""

import pytest

from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.providers.hugging_face_provider import (
    HuggingFaceProvider,
)

pytestmark = pytest.mark.integration

_has_model = None


def _model_available() -> bool:
    global _has_model
    if _has_model is None:
        try:
            provider = HuggingFaceProvider()
            provider._load_engine()
            _has_model = True
        except Exception:  # noqa: BLE001 - model/network unavailable
            _has_model = False
    return _has_model


@pytest.mark.skipif(not _model_available(), reason="NLLB model not available locally")
class TestRealTranslationPipeline:
    def test_translate_single_target(self) -> None:
        provider = HuggingFaceProvider()
        result = provider.translate_batch(
            "Hello world",
            source_language=Language.ENGLISH,
            target_languages=(Language.SPANISH,),
        )
        assert result.source_language is Language.ENGLISH
        assert Language.SPANISH in result.translations
        assert result.translations[Language.SPANISH].strip()

    def test_translate_multiple_targets(self) -> None:
        provider = HuggingFaceProvider()
        result = provider.translate_batch(
            "Hello world",
            source_language=Language.ENGLISH,
            target_languages=(Language.SPANISH, Language.FRENCH),
        )
        assert Language.SPANISH in result.translations
        assert Language.FRENCH in result.translations

    def test_auto_detection_of_spanish(self) -> None:
        provider = HuggingFaceProvider()
        result = provider.translate_batch(
            "El gato duerme en el sofá",
            source_language=Language.AUTO,
            target_languages=(Language.ENGLISH,),
        )
        assert result.source_language is Language.SPANISH
        assert result.translations[Language.ENGLISH]