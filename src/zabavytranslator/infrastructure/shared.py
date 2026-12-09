import logging
import time
from pathlib import Path

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import (
    FileTranslationJob,
    TranslationPayload,
    TranslationResult,
    TranslatorConfig,
)
from zabavytranslator.core.ports import ICommand
from zabavytranslator.infrastructure.files import (
    ReadFileCommand,
    WriteFileCommand,
    build_output_path,
    translate_file_content,
)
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


def start_file_translation(
    source_path: Path,
    output_dir: Path,
    source_language: LanguageType,
    targets: list[LanguageType],
    device: str | None,
    override: bool,
    logger: logging.Logger,
) -> dict[LanguageType, Path]:
    job = FileTranslationJob(
        source_path=source_path,
        output_dir=output_dir,
        source_language=source_language,
        targets=targets,
        device=device,
        override=override,
    )
    ReadFileCommand(job).execute()
    logger.info(
        "Translating file '%s' (%d chars) to %d target(s).",
        source_path,
        len(job.original_content),
        len(targets),
    )
    for target_language in targets:
        logger.debug("Creating translator from '%s' to '%s'.", source_language, target_language)
        config: TranslatorConfig = TranslationModelFactory.create(
            source_language=source_language,
            target_language=target_language,
            device_name=device,
        )
        translator = TextTranslatorCommand(
            config,
            payload=TranslationPayload(
                result={target_language: TranslationResult(target=target_language, result="")},
            ),
        )

        def translate_chunk(text: str, _translator: TextTranslatorCommand = translator) -> str:
            return _translator.translate_text(text)

        job.results[target_language] = translate_file_content(
            job.original_content,
            source_path.suffix,
            translate_chunk,
            override=override,
        )
        logger.debug("Translated file for target '%s'.", target_language.value)

    WriteFileCommand(job).execute()
    outputs = {target: build_output_path(source_path, output_dir, target) for target in targets}
    logger.info("File translation completed (%d outputs).", len(outputs))
    return outputs
