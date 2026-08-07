"""Unit tests for infrastructure/providers/language_detector.py (TK-010)."""

from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.providers.language_detector import detect_language


def test_detect_english() -> None:
    assert detect_language("The quick brown fox and the lazy dog") is Language.ENGLISH


def test_detect_spanish() -> None:
    assert detect_language("El perro y el gato corren en la calle") is Language.SPANISH


def test_detect_french() -> None:
    assert detect_language("Le chat et le chien dans la rue") is Language.FRENCH


def test_detect_german() -> None:
    assert detect_language("Der Hund und die Katze in der Straße") is Language.GERMAN


def test_detect_portuguese() -> None:
    assert detect_language("O cachorro e o gato em uma rua") is Language.PORTUGUESE


def test_detect_italian() -> None:
    assert detect_language("Il cane e il gatto per una strada") is Language.ITALIAN


def test_empty_text_falls_back_to_english() -> None:
    assert detect_language("") is Language.ENGLISH
    assert detect_language("!!!") is Language.ENGLISH


def test_detection_is_case_insensitive() -> None:
    assert detect_language("THE QUICK FOX AND THE LAZY DOG") is Language.ENGLISH