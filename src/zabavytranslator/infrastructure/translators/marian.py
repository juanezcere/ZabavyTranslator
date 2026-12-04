import logging
import time

import torch
from transformers import AutoModelForSeq2SeqLM, MarianTokenizer

from zabavytranslator.domain.enums import LanguageType
from zabavytranslator.domain.ports import TextTranslator

translator_logger: logging.Logger = logging.getLogger(__name__)


class MarianSeq2SeqTranslator(TextTranslator):
    def __init__(self, model_name: str, device: str | None = None) -> None:
        self.model_name: str = model_name
        self.device: str = device or ("cuda" if torch.cuda.is_available() else "cpu")

        load_start: float = time.perf_counter()
        translator_logger.info(
            "Initializing translator model='%s' on device='%s'.",
            self.model_name,
            self.device,
        )

        try:
            self.tokenizer = MarianTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name).to(self.device)
            self.model.eval()
        except Exception as load_error:
            translator_logger.error(
                "Failed loading model='%s' on device='%s': %s",
                self.model_name,
                self.device,
                load_error,
            )
            raise

        load_elapsed_ms: float = (time.perf_counter() - load_start) * 1000
        translator_logger.info(
            "Model='%s' ready on device='%s' in %.2f ms.",
            self.model_name,
            self.device,
            load_elapsed_ms,
        )

    def translate(self, text: str) -> str:
        if not text.strip():
            translator_logger.debug(
                "Skipping inference for blank text with model='%s'.",
                self.model_name,
            )
            return ""

        inference_start: float = time.perf_counter()
        translator_logger.debug(
            "Tokenizing input (chars=%d) for model='%s' on device='%s'.",
            len(text),
            self.model_name,
            self.device,
        )

        encoded_inputs = self.tokenizer(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        ).to(self.device)

        with torch.inference_mode():
            generated_tokens = self.model.generate(**encoded_inputs)

        translated_text: str = self.tokenizer.decode(
            generated_tokens[0],
            skip_special_tokens=True,
        )
        inference_elapsed_ms: float = (time.perf_counter() - inference_start) * 1000
        translator_logger.debug(
            "Inference completed for model='%s' (in_chars=%d, out_chars=%d, duration_ms=%.2f).",
            self.model_name,
            len(text),
            len(translated_text),
            inference_elapsed_ms,
        )
        return translated_text


def build_marian_translator(
    source_language: LanguageType,
    target_language: LanguageType,
    device_name: str | None,
) -> TextTranslator:
    model_identifier: str = f"Helsinki-NLP/opus-mt-{source_language.value}-{target_language.value}"
    translator_logger.debug(
        "Resolved model identifier='%s' for %s -> %s (requested_device=%s).",
        model_identifier,
        source_language.value,
        target_language.value,
        device_name or "auto",
    )
    return MarianSeq2SeqTranslator(
        model_name=model_identifier,
        device=device_name,
    )
