import argparse
import logging
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import uvicorn

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import App, TranslationPayload, TranslationRequest
from zabavytranslator.infrastructure.shared import (
    start_file_translation,
    start_translation,
    time_counter,
)
from zabavytranslator.logger import DEFAULT_LOG_LEVEL, configure_logging

cli_logger = configure_logging("zabavytranslator.cli")


@dataclass(frozen=True)
class APIConfig:
    host: str = "127.0.0.1"
    port: int = 8000
    log_level: int = DEFAULT_LOG_LEVEL


@dataclass(frozen=True)
class GUIConfig:
    app_name: str
    app_title: str
    log_level: int = DEFAULT_LOG_LEVEL


def build_cli_parser(app: App) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=app.name,
        description=app.description,
        exit_on_error=False,
    )
    parser.add_argument(
        "--api",
        dest="api",
        action="store_true",
        help="Start API.",
    )
    parser.add_argument(
        "--gui",
        dest="gui",
        action="store_true",
        help="Start GUI.",
    )
    parser.add_argument(
        "-t",
        "--text",
        dest="text",
        type=str,
        required=False,
        default=None,
        help="Input text to translate.",
    )
    parser.add_argument(
        "-f",
        "--file",
        dest="file",
        type=str,
        required=False,
        default=None,
        help="Input file to translate.",
    )
    parser.add_argument(
        "-s",
        "--source",
        dest="source",
        type=str,
        required=False,
        default="en",
        help="Source language code (e.g., en, es, fr).",
    )
    parser.add_argument(
        "-l",
        "--targets",
        dest="targets",
        type=str,
        required=False,
        default=None,
        help="Comma-separated target language codes (e.g., es,fr,de,it).",
    )
    parser.add_argument(
        "-d",
        "--device",
        dest="device",
        type=str,
        required=False,
        default=None,
        help="Optional device override (e.g., cpu or cuda).",
    )
    parser.add_argument(
        "--override",
        dest="override",
        action="store_true",
        help="Translate JSON keys and markdown code blocks/inline code.",
    )
    parser.add_argument(
        "-o",
        "--output",
        dest="output",
        type=str,
        required=False,
        default=None,
        help="Output directory for translated files.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        dest="verbose",
        action="count",
        default=0,
        help="Enable debug logging output on stderr.",
    )
    parser.add_argument(
        "--host",
        dest="api_host",
        type=str,
        default="127.0.0.1",
        help="Host address to bind the API (default: 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        dest="api_port",
        type=int,
        default=8000,
        help="Port number to bind the API (default: 8000).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 2.1.0",
        help="Display program version.",
    )
    return parser


def start_api_server(config: APIConfig) -> int:
    cli_logger.info("Starting FastAPI server on http://%s:%s", config.host, config.port)
    uvicorn.run(
        "zabavytranslator.presentation.api:translation_app",
        host=config.host,
        port=config.port,
        reload=config.log_level <= 10,
        log_level="debug" if config.log_level <= 10 else "info",
    )
    return 0


def start_gui_window(config: GUIConfig) -> int:
    from zabavytranslator.presentation.gui import start_gui_window as launch_gui_window

    cli_logger.info("Starting GUI window.")
    return launch_gui_window(
        name=config.app_name, title=config.app_title, log_level=config.log_level
    )


SUPPORTED_FILE_EXTENSIONS = {".txt", ".md", ".json"}


def _parse_targets(raw_targets: str) -> list[LanguageType]:
    return [LanguageType(code.strip().lower()) for code in raw_targets.split(",") if code.strip()]


def validate_args(args: argparse.Namespace) -> None:
    if args.text is None and args.file is None:
        raise ValueError("TEXT and FILE arguments have empty values.")
    if args.text is not None and args.file is not None:
        raise ValueError("Use either TEXT or FILE, not both.")
    if args.file is not None:
        args.file = Path(args.file).resolve()
        if not args.file.exists() or not args.file.is_file():
            raise ValueError(f"Input file not found: {args.file}")
        suffix = args.file.suffix.lower()
        if suffix not in SUPPORTED_FILE_EXTENSIONS:
            supported = ", ".join(sorted(SUPPORTED_FILE_EXTENSIONS))
            raise ValueError(
                f"Unsupported file type '{suffix or '(none)'}'. Supported: {supported}"
            )
        if not getattr(args, "output", None):
            raise ValueError("Output directory (-o/--output) is required when using --file.")
        args.output = Path(args.output).resolve()
    else:
        output = getattr(args, "output", None)
        args.output = Path(output).resolve() if output else None
    raw_targets = args.targets if isinstance(args.targets, str) else ",".join(args.targets or [])
    args.targets = _parse_targets(raw_targets)
    if not args.targets:
        raise ValueError("At least one valid target language is required.")
    args.source = (
        args.source
        if isinstance(args.source, LanguageType)
        else LanguageType(str(args.source).strip().lower())
    )
    if not args.device:
        cli_logger.info("Selecting default device as 'cpu'.")


@time_counter(logger=cli_logger)
def start_cli_translation(args: argparse.Namespace) -> TranslationPayload:
    cli_logger.info("Creating translation request.")
    source = (
        args.source
        if isinstance(args.source, LanguageType)
        else LanguageType(str(args.source).strip().lower())
    )
    raw_targets = args.targets
    if isinstance(raw_targets, str):
        targets = _parse_targets(raw_targets)
    else:
        targets = [
            t if isinstance(t, LanguageType) else LanguageType(str(t).strip().lower())
            for t in raw_targets
        ]
    command = TranslationPayload(
        request=TranslationRequest(
            text=str(args.text),
            source=source,
            targets=targets,
            device=args.device,
            override=bool(getattr(args, "override", False)),
        )
    )
    start_translation(command, cli_logger)
    return command


@time_counter(logger=cli_logger)
def start_cli_file_translation(args: argparse.Namespace) -> dict[LanguageType, Path]:
    cli_logger.info("Creating file translation request.")
    return start_file_translation(
        source_path=args.file,
        output_dir=args.output,
        source_language=args.source,
        targets=args.targets,
        device=args.device,
        override=args.override,
        logger=cli_logger,
    )


def parse_args(app: App, parser: argparse.ArgumentParser, argv: Sequence[str] | None = None) -> int:
    args = parser.parse_args(args=list(argv) if argv is not None else None)
    try:
        log_level = logging.DEBUG if args.verbose > 0 else DEFAULT_LOG_LEVEL
        print("Log Level:", log_level)
        cli_logger.setLevel(log_level)
        for handler in cli_logger.handlers:
            if isinstance(handler, logging.FileHandler):
                continue
            handler.setLevel(log_level)
        if args.api:
            api_config = APIConfig(
                host=args.api_host,
                port=args.api_port,
                log_level=log_level,
            )
            return start_api_server(api_config)
        if args.gui:
            gui_config = GUIConfig(
                app_name=app.name,
                app_title=app.title,
                log_level=log_level,
            )
            return start_gui_window(gui_config)
        validate_args(args)
    except (ValueError, KeyError) as err:
        cli_logger.error("Invalid payload data: %s", err)
        return 2
    try:
        if args.file is not None:
            outputs = start_cli_file_translation(args)
            for target, output_path in outputs.items():
                print(f"[{target.value}] {output_path}")
        else:
            payload: TranslationPayload = start_cli_translation(args)
            print(f"[{payload.request.source.value}] {payload.request.text}")
            for entry in payload.result.values():
                print(f"[{entry.target.value}] {entry.result}")
    except (ValueError, KeyError) as err:
        cli_logger.error("Error: %s", err)
        return 1
    return 0
