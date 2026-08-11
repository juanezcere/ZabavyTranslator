"""Unit tests for core/types.py (TK-003)."""

import pytest

from zabavytranslator.core.types import Language


@pytest.mark.parametrize(
    ("member", "iso"),
    [
        (Language.AUTO, "auto"),
        (Language.SPANISH, "es"),
        (Language.ENGLISH, "en"),
        (Language.FRENCH, "fr"),
        (Language.GERMAN, "de"),
        (Language.PORTUGUESE, "pt"),
        (Language.ITALIAN, "it"),
    ],
)
def test_language_iso_codes(member: Language, iso: str) -> None:
    assert member.value == iso
    assert member.iso_code == iso


def test_language_from_code() -> None:
    assert Language.from_code("es") is Language.SPANISH
    assert Language.from_code("fr") is Language.FRENCH
    assert Language.from_code("auto") is Language.AUTO


def test_language_from_code_unknown() -> None:
    with pytest.raises(ValueError, match="Unsupported language code"):
        Language.from_code("xx")


def test_language_from_code_case_sensitive() -> None:
    with pytest.raises(ValueError):
        Language.from_code("ES")
