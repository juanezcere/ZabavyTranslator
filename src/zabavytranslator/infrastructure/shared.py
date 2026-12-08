import logging
import time

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import TranslationPayload, TranslationResult, TranslatorConfig
from zabavytranslator.core.ports import ICommand
from zabavytranslator.infrastructure.translator import TextTranslatorCommand


def time_counter(logger: logging.Logger):
    def decorator(function):
        def wrapper(*args, **kwargs):
            start_time: float = time.perf_counter()
            response = function(*args, **kwargs)
            elapsed_ms: float = (time.perf_counter() - start_time) * 1000.0
            logger.info("%s executed in %.2f ms.", function.__name__, elapsed_ms)
            return response

        return wrapper

    return decorator


class TranslationModelFactory:
    @staticmethod
    def create(
        source_language: LanguageType = LanguageType.English,
        target_language: LanguageType = LanguageType.English,
        device_name: str | None = None,
    ) -> TranslatorConfig:
        model_name: str = f"Helsinki-NLP/opus-mt-{source_language.value}-{target_language.value}"
        device: str = device_name or ("cuda" if torch.cuda.is_available() else "cpu")
        return TranslatorConfig(
            target=target_language,
            model=AutoModelForSeq2SeqLM.from_pretrained(model_name).to(device),
            tokenizer=AutoTokenizer.from_pretrained(model_name),
            device=device,
        )


def start_translation(payload: TranslationPayload, logger: logging.Logger) -> TranslationPayload:
    translators: list[ICommand] = []
    for target_language in payload.request.targets:
        logger.debug(
            "Creating translator from '%s' to '%s'.", payload.request.source, target_language
        )
        config: TranslatorConfig = TranslationModelFactory.create(
            source_language=payload.request.source,
            target_language=target_language,
            device_name=payload.request.device,
        )
        translator = TextTranslatorCommand(config, payload=payload)
        translators.append(translator)
        payload.result[target_language] = TranslationResult(target=target_language, result="")
    logger.info(
        "Translating text (%d chars) to %d target(s).",
        len(payload.request.text),
        len(payload.request.targets),
    )
    logger.debug("Source [%s]: %s", payload.request.source.value, payload.request.text)
    [translator.execute() for translator in translators]
    for entry in payload.result.values():
        logger.debug("Result [%s]: %s", entry.target.value, entry.result)
    logger.info("Translation completed (%d outputs).", len(payload.result))
    return payload
