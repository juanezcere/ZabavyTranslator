import argparse
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import uvicorn

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import App, TranslationPayload, TranslationRequest
from zabavytranslator.infrastructure.shared import start_translation, time_counter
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
        reload=config.log_level > 0,
        log_level=config.log_level,
    )
    return 0


def start_gui_window(config: GUIConfig) -> int:
    from zabavytranslator.presentation.gui import start_gui_window as launch_gui_window

    cli_logger.info("Starting GUI window.")
    return launch_gui_window(
        name=config.app_name, title=config.app_title, log_level=config.log_level
    )


def validate_args(args: argparse.Namespace) -> None:
    if args.text is None and args.file is None:
        raise ValueError("TEXT and FILE arguments have empty values.")
    if args.file is not None:
        cli_logger.warning("FILE feature is not supported yet.")
        args.file = Path(args.file).resolve()
    if not args.targets:
        raise ValueError("At least one valid target language is required.")
    if not args.source:
        cli_logger.info("Selecting default source language as 'en'.")
    if not args.device:
        cli_logger.info("Selecting default device as 'cpu'.")


@time_counter(logger=cli_logger)
def start_cli_translation(args: argparse.Namespace) -> TranslationPayload:
    cli_logger.info("Creating translation request.")
    command = TranslationPayload(
        request=TranslationRequest(
            text=str(args.text),
            source=LanguageType(args.source.strip().lower()),
            targets=[LanguageType(code.strip().lower()) for code in args.targets.split(",")],
            device=args.device,
        )
    )
    start_translation(command, cli_logger)
    return command


def parse_args(app: App, parser: argparse.ArgumentParser, argv: Sequence[str] | None = None) -> int:
    args = parser.parse_args(args=list(argv) if argv is not None else None)
    try:
        log_level = args.verbose * 10
        print("Log Level:", log_level)
        cli_logger.setLevel(log_level)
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
        payload: TranslationPayload = start_cli_translation(args)
        print(f"[{payload.request.source.value}] {payload.request.text}")
        for entry in payload.result.values():
            print(f"[{entry.target.value}] {entry.result}")
    except (ValueError, KeyError) as err:
        cli_logger.error("Error: %s", err)
        return 1
    return 0
