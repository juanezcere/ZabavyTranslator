from collections.abc import Callable
import logging

from zabavytranslator.domain.enums import LanguageType
from zabavytranslator.domain.models import (
    TranslatedEntry,
    TranslationBatchOutcome,
    TranslationCommand,
)
from zabavytranslator.domain.ports import TextTranslator

TranslatorFactory = Callable[[LanguageType, LanguageType, str | None], TextTranslator]
service_logger: logging.Logger = logging.getLogger(__name__)


class TranslateTextBatchUseCase:
    def __init__(
        self,
        translator_factory: TranslatorFactory,
        logger_instance: logging.Logger | None = None,
    ) -> None:
        self._translator_factory: TranslatorFactory = translator_factory
        self._logger: logging.Logger = logger_instance or service_logger
        self._translator_cache: dict[
            tuple[LanguageType, LanguageType, str | None], TextTranslator
        ] = {}

    def _resolve_translator(
        self,
        source_language: LanguageType,
        target_language: LanguageType,
        device_name: str | None,
    ) -> TextTranslator:
        cache_key: tuple[LanguageType, LanguageType, str | None] = (
            source_language,
            target_language,
            device_name,
        )
        if cache_key not in self._translator_cache:
            self._logger.info(
                "Loading translator for %s -> %s (device=%s)",
                source_language.value,
                target_language.value,
                device_name or "auto",
            )
            self._translator_cache[cache_key] = self._translator_factory(
                source_language,
                target_language,
                device_name,
            )
            self._logger.debug("Cached translator instance for key %s", cache_key)
        else:
            self._logger.debug("Reusing cached translator for key %s", cache_key)

        return self._translator_cache[cache_key]

    def execute(self, command: TranslationCommand) -> TranslationBatchOutcome:
        if not command.source_text.strip():
            self._logger.warning("Rejected empty or whitespace-only source_text.")
            raise ValueError("Source text cannot be empty or whitespace.")

        unique_targets: list[LanguageType] = []
        seen_languages: set[LanguageType] = set()
        for target_language in command.target_languages:
            if target_language == command.source_language:
                self._logger.debug(
                    "Skipping target language '%s' because it matches source language.",
                    target_language.value,
                )
                continue
            if target_language in seen_languages:
                self._logger.debug(
                    "Skipping duplicate target language '%s'.",
                    target_language.value,
                )
                continue
            seen_languages.add(target_language)
            unique_targets.append(target_language)

        self._logger.info(
            "Starting batch translation: source='%s', targets=%s, chars=%d",
            command.source_language.value,
            [target.value for target in unique_targets],
            len(command.source_text),
        )

        translated_entries: list[TranslatedEntry] = []
        for target_language in unique_targets:
            translator_instance: TextTranslator = self._resolve_translator(
                source_language=command.source_language,
                target_language=target_language,
                device_name=command.device_name,
            )
            self._logger.debug("Translating text into '%s'...", target_language.value)
            translated_value: str = translator_instance.translate(text=command.source_text)
            translated_entries.append(
                TranslatedEntry(
                    target_language=target_language,
                    translated_text=translated_value,
                )
            )

        self._logger.info(
            "Finished batch translation: source='%s', completed_targets=%d",
            command.source_language.value,
            len(translated_entries),
        )

        return TranslationBatchOutcome(
            source_language=command.source_language,
            translations=tuple(translated_entries),
        )
