from collections.abc import Callable, Sequence

from zabavytranslator.domain.enums import LanguageType
from zabavytranslator.domain.models import (
    TranslatedEntry,
    TranslationBatchOutcome,
    TranslationCommand,
)
from zabavytranslator.domain.ports import TextTranslator

TranslatorFactory = Callable[[LanguageType, LanguageType, str | None], TextTranslator]


class TranslateTextBatchUseCase:
    def __init__(self, translator_factory: TranslatorFactory) -> None:
        self._translator_factory: TranslatorFactory = translator_factory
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
            self._translator_cache[cache_key] = self._translator_factory(
                source_language,
                target_language,
                device_name,
            )
        return self._translator_cache[cache_key]

    def execute(self, command: TranslationCommand) -> TranslationBatchOutcome:
        if not command.source_text.strip():
            raise ValueError("Source text cannot be empty or whitespace.")

        unique_targets: list[LanguageType] = []
        seen_languages: set[LanguageType] = set()
        for target_language in command.target_languages:
            if target_language == command.source_language or target_language in seen_languages:
                continue
            seen_languages.add(target_language)
            unique_targets.append(target_language)

        translated_entries: list[TranslatedEntry] = []
        for target_language in unique_targets:
            translator_instance: TextTranslator = self._resolve_translator(
                source_language=command.source_language,
                target_language=target_language,
                device_name=command.device_name,
            )
            translated_value: str = translator_instance.translate(text=command.source_text)
            translated_entries.append(
                TranslatedEntry(
                    target_language=target_language,
                    translated_text=translated_value,
                )
            )

        return TranslationBatchOutcome(
            source_language=command.source_language,
            translations=tuple(translated_entries),
        )
