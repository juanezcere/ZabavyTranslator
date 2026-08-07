"""Domain types for Zabavy Translator."""

from enum import Enum


class Language(Enum):
    """Supported languages mapped to their ISO 639-1 codes.

    AUTO is a sentinel used to request automatic source-language detection.
    """

    AUTO = "auto"
    SPANISH = "es"
    ENGLISH = "en"
    FRENCH = "fr"
    GERMAN = "de"
    PORTUGUESE = "pt"
    ITALIAN = "it"

    @property
    def iso_code(self) -> str:
        """Return the ISO 639-1 code of the language."""
        return self.value

    @classmethod
    def from_code(cls, code: str) -> "Language":
        """Resolve a language from its ISO code.

        Args:
            code: ISO 639-1 code (e.g. ``"es"``).

        Returns:
            The matching :class:`Language`.

        Raises:
            ValueError: If the code does not match any supported language.
        """
        for language in cls:
            if language.value == code:
                return language
        raise ValueError(f"Unsupported language code: {code!r}")
