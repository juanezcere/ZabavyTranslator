import argparse
from collections.abc import Sequence
import logging
import sys
import uvicorn

from zabavytranslator.application.translate import TranslateTextBatchUseCase
from zabavytranslator.domain.enums import LanguageType
from zabavytranslator.domain.models import TranslationBatchOutcome, TranslationCommand
from zabavytranslator.infrastructure.translators.marian import build_marian_translator

cli_logger: logging.Logger = logging.getLogger("zabavytranslator.cli")


def configure_cli_logging(verbose_mode: bool = False) -> logging.Logger:
    log_level: int = logging.DEBUG if verbose_mode else logging.INFO
    cli_logger.setLevel(log_level)
    cli_logger.propagate = False

    if not cli_logger.handlers:
        stderr_handler: logging.StreamHandler = logging.StreamHandler(stream=sys.stderr)
        log_formatter: logging.Formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        stderr_handler.setFormatter(log_formatter)
        cli_logger.addHandler(stderr_handler)

    cli_logger.setLevel(log_level)
    return cli_logger


def parse_language_list(raw_languages: str) -> tuple[LanguageType, ...]:
    parsed_languages: list[LanguageType] = []
    for raw_code in raw_languages.split(","):
        cleaned_code: str = raw_code.strip().lower()
        if not cleaned_code:
            continue
        parsed_languages.append(LanguageType(cleaned_code))
    return tuple(parsed_languages)


def add_translation_arguments(target_parser: argparse.ArgumentParser) -> None:
    target_parser.add_argument(
        "--text",
        dest="source_text",
        type=str,
        required=True,
        help="Input text to translate.",
    )
    target_parser.add_argument(
        "--source",
        dest="source_language_raw",
        type=str,
        default=LanguageType.English.value,
        help="Source language code.",
    )
    target_parser.add_argument(
        "--targets",
        dest="target_languages_raw",
        type=str,
        required=True,
        help="Comma-separated target language codes.",
    )
    target_parser.add_argument(
        "--device",
        dest="device_name",
        type=str,
        default=None,
        help="Optional execution device override.",
    )
    target_parser.add_argument(
        "--verbose",
        dest="verbose_mode",
        action="store_true",
        help="Enable debug logging output on stderr.",
    )


def build_cli_parser() -> argparse.ArgumentParser:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        prog="ZabavyTranslator",
        description="Translate text via CLI or launch the HTTP API.",
    )
    add_translation_arguments(target_parser=parser)
    return parser


def build_api_parser() -> argparse.ArgumentParser:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        prog="zabavytranslator api",
        description="Start the FastAPI HTTP server.",
    )
    parser.add_argument(
        "--host",
        dest="api_host",
        type=str,
        default="127.0.0.1",
        help="Host address to bind (default: 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        dest="api_port",
        type=int,
        default=8000,
        help="Port number to bind (default: 8000).",
    )
    parser.add_argument(
        "--verbose",
        dest="verbose_mode",
        action="store_true",
        help="Enable debug logging output on stderr.",
    )
    return parser


def execute_cli_translation(
    source_text: str,
    source_language: LanguageType,
    target_languages: tuple[LanguageType, ...],
    device_name: str | None = None,
) -> TranslationBatchOutcome:
    cli_logger.debug(
        "Building translation use case: source=%s, targets=%s, device=%s",
        source_language.value,
        [target.value for target in target_languages],
        device_name or "auto",
    )
    use_case: TranslateTextBatchUseCase = TranslateTextBatchUseCase(
        translator_factory=build_marian_translator,
    )
    command: TranslationCommand = TranslationCommand(
        source_text=source_text,
        source_language=source_language,
        target_languages=target_languages,
        device_name=device_name,
    )
    return use_case.execute(command=command)


def main(argv: Sequence[str] | None = None) -> int:
    raw_args: list[str] = list(argv) if argv is not None else sys.argv[1:]

    if raw_args and raw_args[0] == "api":
        api_args: argparse.Namespace = build_api_parser().parse_args(args=raw_args[1:])
        configure_cli_logging(verbose_mode=api_args.verbose_mode)
        cli_logger.info(
            "Starting FastAPI server on http://%s:%s",
            api_args.api_host,
            api_args.api_port,
        )
        uvicorn.run(
            "zabavytranslator.infrastructure.interfaces.api:translation_app",
            host=api_args.api_host,
            port=api_args.api_port,
            reload=api_args.verbose_mode,
        )
        return 0

    parser: argparse.ArgumentParser = build_cli_parser()
    try:
        parsed_args: argparse.Namespace = parser.parse_args(args=raw_args)
        configure_cli_logging(verbose_mode=parsed_args.verbose_mode)
        source_language: LanguageType = LanguageType(
            parsed_args.source_language_raw.strip().lower()
        )
        target_languages: tuple[LanguageType, ...] = parse_language_list(
            raw_languages=parsed_args.target_languages_raw
        )
    except ValueError as validation_error:
        configure_cli_logging(verbose_mode=False)
        cli_logger.error("Invalid language code: %s", validation_error)
        return 2

    if not target_languages:
        cli_logger.error("At least one valid target language is required.")
        return 2

    cli_logger.info(
        "Running translation from '%s' to %s",
        source_language.value,
        [target.value for target in target_languages],
    )

    try:
        outcome: TranslationBatchOutcome = execute_cli_translation(
            source_text=parsed_args.source_text,
            source_language=source_language,
            target_languages=target_languages,
            device_name=parsed_args.device_name,
        )
    except ValueError as execution_error:
        cli_logger.error("Translation error: %s", execution_error)
        return 1

    cli_logger.info(f"[{source_language.value}] {parsed_args.source_text}")
    for entry in outcome.translations:
        cli_logger.info(f"[{entry.target_language.value}] {entry.translated_text}")

    cli_logger.info("Translation batch completed (%d outputs).", len(outcome.translations))
    return 0


if __name__ == "__main__":
    sys.exit(main())
