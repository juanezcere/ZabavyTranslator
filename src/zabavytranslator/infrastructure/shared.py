import logging
import sys
import time

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import (TranslationPayload,
                                          TranslationResult, TranslatorConfig)
from zabavytranslator.core.ports import ICommand
from zabavytranslator.infrastructure.translator import TextTranslator


def configure_logging(logger: logging.Logger, log_level: int = logging.INFO) -> logging.Logger:
    logger.setLevel(log_level)
    logger.propagate = False
    if not logger.handlers:
        stderr_handler: logging.StreamHandler = logging.StreamHandler(
            stream=sys.stderr)
        log_formatter: logging.Formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        stderr_handler.setFormatter(log_formatter)
        logger.addHandler(stderr_handler)
    logger.setLevel(log_level)
    return logger


def time_counter(logger: logging.Logger):
    def decorator(function):
        def wrapper(*args, **kwargs):
            start_time: float = time.perf_counter()
            response = function(*args, **kwargs)
            elapsed_ms: float = (time.perf_counter() - start_time) * 1000.0
            logger.info(
                f"{function.__name__} executed in {elapsed_ms:0.2f} ms.")
            return response
        return wrapper
    return decorator


class TranslationModelFactory:
    @staticmethod
    def create(source_language: LanguageType = LanguageType.English, target_language: LanguageType = LanguageType.English, device_name: str | None = None) -> TranslatorConfig:
        model_name: str = f"Helsinki-NLP/opus-mt-{source_language.value}-{target_language.value}"
        device: str = device_name or (
            "cuda" if torch.cuda.is_available() else "cpu")
        return TranslatorConfig(
            target=target_language,
            model=AutoModelForSeq2SeqLM.from_pretrained(model_name).to(device),
            tokenizer=AutoTokenizer.from_pretrained(model_name),
            device=device
        )


def start_translation(payload: TranslationPayload, logger: logging.Logger):
    translators: list[ICommand] = []
    for target_language in payload.request.targets:
        logger.debug(
            f"Creating Translator from '{payload.request.source}' to '{target_language}'.")
        config: TranslatorConfig = TranslationModelFactory.create(
            source_language=payload.request.source,
            target_language=target_language,
            device_name=payload.request.device,
        )
        translator = TextTranslator(config, payload=payload)
        translators.append(translator)
        payload.result[target_language] = TranslationResult(
            target=target_language,
            result="",
        )
    logger.info(f"Translating text '{payload.request.text}'...")
    for translator in translators:
        translator.execute()
    logger.info(f"[{payload.request.source.value}] {payload.request.text}")
    logger.info("-"*24)
    for entry in payload.result.values():
        logger.info(f"[{entry.target.value}] {entry.result}")
    logger.info("-"*24)
    logger.info(
        f"Translation batch completed ({len(payload.result)} outputs).")
    return payload
