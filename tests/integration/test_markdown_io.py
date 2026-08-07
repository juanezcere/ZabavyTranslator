"""Integration tests for file I/O helpers (REQ-006, REQ-007, TK-013)."""

from pathlib import Path

import pytest

from zabavytranslator.core.exceptions import DocumentProcessError
from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.processors.file_io import (
    output_path_for,
    read_document,
    write_document,
)

SPANISH_TEXT = "Hola, mundo — traducción con acentos y símbolos €."


def test_write_and_read_utf8_roundtrip(tmp_path: Path) -> None:
    target = tmp_path / "manual_es.md"
    write_document(target, SPANISH_TEXT)
    assert target.read_bytes().decode("utf-8") == SPANISH_TEXT
    assert read_document(target) == SPANISH_TEXT


def test_output_path_pattern(tmp_path: Path) -> None:
    src = tmp_path / "docs" / "manual.md"
    assert output_path_for(src, Language.SPANISH) == tmp_path / "docs" / "manual_es.md"
    assert output_path_for(src, Language.FRENCH) == tmp_path / "docs" / "manual_fr.md"


def test_output_path_for_output_dir(tmp_path: Path) -> None:
    src = tmp_path / "docs" / "manual.md"
    out_dir = tmp_path / "translated"
    assert output_path_for(src, Language.SPANISH, out_dir) == (
        out_dir / "manual_es.md"
    )


def test_output_path_extension_preserved(tmp_path: Path) -> None:
    src = tmp_path / "manual.markdown"
    assert output_path_for(src, Language.ITALIAN) == tmp_path / "manual_it.markdown"


def test_write_creates_parent_dirs(tmp_path: Path) -> None:
    target = tmp_path / "out" / "deeper" / "manual_de.md"
    write_document(target, "text")
    assert target.exists()
    assert target.read_text(encoding="utf-8") == "text"


def test_read_missing_file_raises_domain_error(tmp_path: Path) -> None:
    with pytest.raises(DocumentProcessError, match="Cannot read"):
        read_document(tmp_path / "nope.md")


def test_write_when_parent_is_a_file_raises(tmp_path: Path) -> None:
    blocker = tmp_path / "blocker"
    blocker.write_text("not a dir", encoding="utf-8")
    with pytest.raises(DocumentProcessError, match="Cannot write"):
        write_document(blocker / "x.md", "content")