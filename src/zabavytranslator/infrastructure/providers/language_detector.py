"""Lightweight source-language detection for auto-detection (REQ-004, TK-010).

Uses stopword frequency heuristics over the supported languages. No external
dependencies — kept deliberately small and deterministic enough to unit test
without loading a model.
"""

from __future__ import annotations

from collections import Counter

from zabavytranslator.core.types import Language

_STOPWORDS: dict[Language, frozenset[str]] = {
    Language.ENGLISH: frozenset(
        {
            "the",
            "and",
            "of",
            "to",
            "a",
            "in",
            "is",
            "for",
            "that",
            "it",
            "with",
            "as",
        }
    ),
    Language.SPANISH: frozenset(
        {
            "el",
            "la",
            "de",
            "que",
            "y",
            "en",
            "los",
            "del",
            "las",
            "por",
            "con",
            "para",
        }
    ),
    Language.FRENCH: frozenset(
        {
            "le",
            "la",
            "de",
            "et",
            "les",
            "des",
            "en",
            "un",
            "du",
            "une",
            "que",
            "pour",
        }
    ),
    Language.GERMAN: frozenset(
        {
            "der",
            "die",
            "das",
            "und",
            "in",
            "den",
            "von",
            "zu",
            "mit",
            "ist",
            "für",
            "auf",
        }
    ),
    Language.PORTUGUESE: frozenset(
        {
            "o",
            "de",
            "que",
            "a",
            "e",
            "do",
            "da",
            "em",
            "os",
            "um",
            "para",
            "as",
        }
    ),
    Language.ITALIAN: frozenset(
        {
            "il",
            "di",
            "che",
            "la",
            "e",
            "un",
            "del",
            "per",
            "una",
            "con",
            "nel",
            "dei",
        }
    ),
}


def detect_language(text: str) -> Language:
    """Detect the dominant language of ``text`` (TK-010).

    Falls back to :data:`Language.ENGLISH` when no language yields a clear
    signal (e.g. very short or stopword-free text).

    Args:
        text: Source text to classify.

    Returns:
        The detected :class:`Language`.
    """
    normalized = "".join(ch for ch in text.lower() if ch.isalpha() or ch.isspace())
    tokens = normalized.split()
    if not tokens:
        return Language.ENGLISH

    counts = {language: 0 for language in _STOPWORDS}
    for token in tokens:
        for language, words in _STOPWORDS.items():
            if token in words:
                counts[language] += 1

    ranked = Counter(counts)
    best, best_count = ranked.most_common(1)[0]
    if best_count == 0:
        return Language.ENGLISH
    return best