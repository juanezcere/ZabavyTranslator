"""Translation provider contract (REQ-001).

Defines the single abstraction the application layer depends on. Implementations
live in ``infrastructure/providers`` and are injected, so the core never knows
about a concrete engine (Dependency Inversion).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from zabavytranslator.core.models import TranslationResult
from zabavytranslator.core.types import Language


class ITranslatorProvider(ABC):
    """Contract for entities able to translate text into multiple languages.

    Keeping this interface small and specific honours Interface Segregation
    (REQ-001). Implementations translate language codes into their engine
    representations (e.g. NLLB tokenizer tags in `HuggingFaceProvider`).
    """

    @abstractmethod
    def translate_batch(
        self,
        text: str,
        *,
        source_language: Language,
        target_languages: tuple[Language, ...],
    ) -> TranslationResult:
        """Translate ``text`` into every target language (REQ-003).

        Args:
            text: The plain text to translate.
            source_language: The resolved source language. Must not be
                ``Language.AUTO`` by the time it reaches a provider.
            target_languages: One or more destination languages.

        Returns:
            A :class:`TranslationResult` holding one translation per target.

        Raises:
            TranslationError: If inference fails. A failure in one target
                language must not interrupt the remaining ones (REQ-003).
        """