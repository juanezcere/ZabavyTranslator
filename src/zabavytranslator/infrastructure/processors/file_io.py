"""File persistence for translated documents (REQ-006, REQ-007, TK-013).

Responsible for reading a Markdown file and writing translated outputs using the
``<filename>_<language>.<extension>`` naming pattern with strict UTF-8. All
I/O errors are wrapped in :class:`DocumentProcessError` and logged at ERROR
level.
"""

from __future__ import annotations

import logging
from pathlib import Path

from zabavytranslator.core.exceptions import DocumentProcessError
from zabavytranslator.core.types import Language

logger = logging.getLogger(__name__)


def read_document(path: Path) -> str:
    """Read a document as UTF-8 text (REQ-006).

    Args:
        path: The input file path.

    Returns:
        The file content decoded as UTF-8.

    Raises:
        DocumentProcessError: If the file cannot be read.
    """
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        logger.error("Failed to read document %s: %s", path, exc)
        raise DocumentProcessError(f"Cannot read document {path}") from exc


def output_path_for(
    source: Path,
    language: Language,
    output_dir: Path | None = None,
) -> Path:
    """Build the output path using the ``<name>_<lang>.<ext>`` pattern (REQ-006).

    Args:
        source: Input file path.
        language: Target language for the translated file.
        output_dir: Optional destination directory. When ``None``, the output
            file is created next to ``source``. The path is used as-is
            (relative paths resolve against the current working directory).

    Returns:
        The translated output path.
    """
    filename = f"{source.stem}_{language.iso_code}{source.suffix}"
    if output_dir is None:
        return source.with_name(filename)
    return output_dir / filename


def write_document(path: Path, content: str) -> Path:
    """Write ``content`` to ``path`` as strict UTF-8 (REQ-006).

    Args:
        path: Target file path.
        content: Content to persist.

    Returns:
        The path written to.

    Raises:
        DocumentProcessError: If writing fails.
    """
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        logger.info("Wrote translated document %s", path)
    except OSError as exc:
        logger.error("Failed to write document %s: %s", path, exc)
        raise DocumentProcessError(f"Cannot write document {path}") from exc
    return path