"""Immutable data transfer objects (DTOs) for the domain (REQ-001, REQ-003, REQ-004)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from zabavytranslator.core.types import Language


@dataclass(frozen=True, slots=True)
class TranslationRequest:
    """A request to translate a piece of plain text into one or more languages.

    Attributes:
        text: The source plain-text to translate.
        source_language: The source language, or ``Language.AUTO`` to trigger
            automatic detection (REQ-004).
        target_languages: The ordered destination languages (REQ-003). At least
            one must be provided and it must not include ``Language.AUTO``.
    """

    text: str
    source_language: Language
    target_languages: tuple[Language, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not self.text:
            raise ValueError("Text to translate must not be empty.")
        if not self.target_languages:
            raise ValueError("At least one target language is required.")
        if Language.AUTO in self.target_languages:
            raise ValueError("Language.AUTO cannot be a translation target.")


@dataclass(frozen=True, slots=True)
class TranslationResult:
    """The outcome of a multi-target translation (REQ-003, REQ-004).

    Attributes:
        source_language: The resolved source language. When the request used
            ``Language.AUTO`` this holds the detected language (REQ-004).
        translations: Mapping of target language to its translated text.
    """

    source_language: Language
    translations: dict[Language, str] = field(default_factory=dict)

    def translated(self, target: Language) -> str | None:
        """Return the translation for a target language, if present."""
        return self.translations.get(target)


@dataclass(frozen=True, slots=True)
class TranslatedDocument:
    """A translated document persisted to disk (REQ-006).

    Attributes:
        source_path: The original input document path.
        source_language: The resolved source language.
        outputs: Mapping of target language to the generated output file path.
    """

    source_path: Path
    source_language: Language
    outputs: dict[Language, Path] = field(default_factory=dict)