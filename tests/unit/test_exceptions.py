"""Unit tests for core/exceptions.py (TK-005)."""

import pytest

from zabavytranslator.core.exceptions import (
    DocumentProcessError,
    TranslationError,
    ZabavyError,
)


def test_translation_error_is_domain_error() -> None:
    assert issubclass(TranslationError, ZabavyError)
    assert issubclass(TranslationError, Exception)


def test_document_process_error_is_domain_error() -> None:
    assert issubclass(DocumentProcessError, ZabavyError)
    assert issubclass(DocumentProcessError, Exception)


def test_translation_error_carries_message() -> None:
    error = TranslationError("model failed")
    assert str(error) == "model failed"


def test_document_process_error_carries_message() -> None:
    error = DocumentProcessError("missing file: x.md")
    assert "missing file" in str(error)


def test_catch_as_base_domain_error() -> None:
    with pytest.raises(ZabavyError):
        raise TranslationError("boom")
