from dataclasses import dataclass

from zabavytranslator.domain.enums import LanguageType


@dataclass(frozen=True)
class TranslationCommand:
    source_text: str
    source_language: LanguageType
    target_languages: tuple[LanguageType, ...]
    device_name: str | None = None


@dataclass(frozen=True)
class TranslatedEntry:
    target_language: LanguageType
    translated_text: str


@dataclass(frozen=True)
class TranslationBatchOutcome:
    source_language: LanguageType
    translations: tuple[TranslatedEntry, ...]
