"""Unit tests for infrastructure/processors/file_io.py (output path logic)."""

from pathlib import Path

from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.processors.file_io import (
    output_path_for,
    write_document,
)


def test_output_path_for_defaults_to_source_directory() -> None:
    source = Path("docs/manual.md")
    assert output_path_for(source, Language.SPANISH) == Path("docs/manual_es.md")


def test_output_path_for_uses_output_dir(tmp_path: Path) -> None:
    source = tmp_path / "manual.md"
    out_dir = tmp_path / "translations"
    assert output_path_for(source, Language.FRENCH, out_dir) == (
        out_dir / "manual_fr.md"
    )


def test_output_path_for_keeps_extension(tmp_path: Path) -> None:
    source = tmp_path / "manual.md"
    assert output_path_for(source, Language.ITALIAN, tmp_path).suffix == ".md"


def test_write_document_creates_output_dir(tmp_path: Path) -> None:
    out_dir = tmp_path / "deep" / "nested"
    path = out_dir / "manual_it.md"
    write_document(path, "# Ciao")
    assert path.exists()
    assert path.read_text(encoding="utf-8") == "# Ciao"