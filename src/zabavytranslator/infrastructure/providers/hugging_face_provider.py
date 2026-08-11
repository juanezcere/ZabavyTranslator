"""Hugging Face NLLB translation provider running locally on CPU (REQ-002, REQ-003, TK-009).

Concrete implementation of :class:`ITranslatorProvider` using the
``facebook/nllb-200-distilled-600M`` multilingual model directly with
``AutoModelForSeq2SeqLM`` + ``AutoTokenizer`` (Transformers 5.x removed the
``translation`` pipeline task, so inference is driven explicitly).

The model is loaded lazily on first use, runs forced on CPU under
``torch.no_grad()`` and makes no HTTP calls once cached locally (REQ-002). The
engine components are injected via an ``engine_factory`` so tests can substitute
fakes without loading the model. A failure in one target language does not stop
the remaining ones (REQ-003).
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from zabavytranslator.application.translator_interface import ITranslatorProvider
from zabavytranslator.core.exceptions import TranslationError
from zabavytranslator.core.models import TranslationResult
from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.providers.language_detector import detect_language

logger = logging.getLogger(__name__)

MODEL_ID = "facebook/nllb-200-distilled-600M"
DEVICE = "cpu"

# NLLB (Flores-200) language tags understood by the NLLB tokenizer.
_NLLB_CODE: dict[Language, str] = {
    Language.SPANISH: "spa_Latn",
    Language.ENGLISH: "eng_Latn",
    Language.FRENCH: "fra_Latn",
    Language.GERMAN: "deu_Latn",
    Language.PORTUGUESE: "por_Latn",
    Language.ITALIAN: "ita_Latn",
}

Model = Any
Tokenizer = Any


class HuggingFaceProvider(ITranslatorProvider):
    """NLLB seq2seq provider constrained to CPU (REQ-002)."""

    def __init__(
        self,
        engine_factory: Callable[[], tuple[Model, Tokenizer]] | None = None,
    ) -> None:
        self._engine_factory = engine_factory
        self._model: Model | None = None
        self._tokenizer: Tokenizer | None = None
        self._loaded = False

    @property
    def model_id(self) -> str:
        return MODEL_ID

    def _load_engine(self) -> None:
        """Lazily construct, cache and pin the model to CPU (REQ-002)."""
        logger.info("Loading NLLB model %s on %s", MODEL_ID, DEVICE)
        if self._engine_factory is not None:
            model, tokenizer = self._engine_factory()
        else:
            import torch
            from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

            tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
            model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_ID)
            model.to(torch.device(DEVICE))
            model.eval()

        self._model = model
        self._tokenizer = tokenizer
        self._loaded = True

    def _to_nllb_code(self, language: Language) -> str:
        try:
            return _NLLB_CODE[language]
        except KeyError as exc:
            raise TranslationError(f"No NLLB language tag for {language}") from exc

    def _translate_to(self, text: str, source: Language, target: Language) -> str:
        """Translate ``text`` into a single target language (REQ-002)."""
        try:
            import torch

            if not self._loaded or self._model is None or self._tokenizer is None:
                self._load_engine()
            model = self._model
            tokenizer = self._tokenizer

            target_tag = self._to_nllb_code(target)
            source_tag = self._to_nllb_code(source)
            tokenizer.set_src_lang_special_tokens(source_tag)
            target_bos_id = tokenizer.convert_tokens_to_ids(target_tag)

            with torch.no_grad():
                inputs = tokenizer(
                    text,
                    return_tensors="pt",
                )
                input_ids = inputs["input_ids"].to(torch.device(DEVICE))
                outputs = model.generate(
                    input_ids,
                    forced_bos_token_id=target_bos_id,
                    num_beams=4,
                    max_length=512,
                )
            return tokenizer.decode(outputs[0], skip_special_tokens=True)
        except TranslationError:
            raise
        except Exception as exc:
            logger.exception("Inference failed for %s", target)
            raise TranslationError(f"Translation to {target} failed") from exc

    def translate_batch(
        self,
        text: str,
        *,
        source_language: Language,
        target_languages: tuple[Language, ...],
    ) -> TranslationResult:
        if source_language is Language.AUTO:
            source_language = detect_language(text)
            logger.info("Auto-detected source language: %s", source_language)

        translations: dict[Language, str] = {}
        for target in target_languages:
            try:
                translations[target] = self._translate_to(text, source_language, target)
                logger.info("Translated %s -> %s", source_language, target)
            except TranslationError:
                logger.warning("Skipping failed target language %s", target)
                continue

        return TranslationResult(
            source_language=source_language,
            translations=translations,
        )