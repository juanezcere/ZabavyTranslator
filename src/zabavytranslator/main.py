"""CLI entry point for Zabavy Translator (REQ-001, TK-015).

The console script ``zabavytranslator`` points here via
``zabavytranslator:main`` (pyproject entry point). It wires the default
concrete provider/processor and runs the document translation flow.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.logging.logger_config import configure_logging
from zabavytranslator.infrastructure.processors.markdown_processor import MarkdownProcessor
from zabavytranslator.infrastructure.providers.hugging_face_provider import HuggingFaceProvider
from zabavytranslator.services.translation_service import TranslationService

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="zabavytranslator",
        description="Translate Markdown documents into multiple languages "
        "using a local CPU Hugging Face model.",
    )
    parser.add_argument(
        "input",
        type=Path,
        help="Input Markdown file (.md) to translate.",
    )
    parser.add_argument(
        "-t",
        "--target",
        action="append",
        required=True,
        dest="targets",
        metavar="LANG",
        help="Target language ISO code (es, en, fr, de, pt, it). "
        "Repeat for multiple targets.",
    )
    parser.add_argument(
        "-s",
        "--source",
        type=str,
        default="auto",
        metavar="LANG",
        help="Source language ISO code, or 'auto' to detect (default: auto).",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help="Destination directory for translated files. Created if it does "
        "not exist. Defaults to the source file's directory.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_const",
        const=logging.DEBUG,
        default=None,
        help="Enable DEBUG-level logging.",
    )
    return parser


def _parse_language(value: str) -> Language:
    return Language.from_code(value)


def main(argv: list[str] | None = None) -> None:
    """Run the CLI (REQ-015).

    Args:
        argv: Optional argument list; ``None`` uses ``sys.argv[1:]``.

    Raises:
        SystemExit: Always, with code 0 on success and 2 on argument errors.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    configure_logging(level=args.verbose)
    logger.debug("Parsed CLI args: %s", args)

    try:
        source_language = _parse_language(args.source)
        target_languages = tuple(_parse_language(t) for t in args.targets)
    except ValueError as exc:
        parser.error(str(exc))

    if not args.input.exists():
        parser.error(f"Input file not found: {args.input}")

    service = TranslationService(HuggingFaceProvider(), MarkdownProcessor())
    result = service.translate_document(
        args.input,
        source_language=source_language,
        target_languages=target_languages,
        output_dir=args.output_dir,
    )

    print(f"Source language: {result.source_language.iso_code}")
    for lang, path in result.outputs.items():
        print(f"  {lang.iso_code}: {path}")
    if not result.outputs:
        print("No translations were produced.", file=sys.stderr)


if __name__ == "__main__":
    main()