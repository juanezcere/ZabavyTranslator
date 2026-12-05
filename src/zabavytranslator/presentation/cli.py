import argparse
import logging
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
import time
from typing import Any

import uvicorn

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import (App, PipelinePayload,
                                          TranslationRequest)
from zabavytranslator.infrastructure.mlopus import build_translate_flow

cli_logger: logging.Logger = logging.getLogger("zabavytranslator.cli")


def configure_cli_logging(log_level: int = logging.INFO) -> logging.Logger:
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


@dataclass(frozen=True)
class APIConfig:
    host: str = "127.0.0.1"
    port: int = 8000
    reload: bool = False


@dataclass(frozen=True)
class GUIConfig:
    reload: bool = False


@dataclass(frozen=True)
class TranslationDTO:
    source_text: str
    source_language: LanguageType = LanguageType.English
    target_languages: list[LanguageType] = field(default_factory=list)
    device_name: str | None = None


def build_cli_parser(app: App) -> argparse.ArgumentParser:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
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


def start_api_server(config: APIConfig):
    cli_logger.info(f"Starting FastAPI server on http://{config.host}:{config.port}")
    uvicorn.run(
        "zabavytranslator.presentation.api:translation_app",
        host=config.host,
        port=config.port,
        reload=config.reload,
    )
    return 0


def start_gui_window(config: GUIConfig):
    cli_logger.info(f"Starting GUI window.")
    return 0


def parse_args(parser: argparse.ArgumentParser, argv: Secuence[str] | None = None) -> int:
    args: argparse.Namespace = parser.parse_args(args=list(argv) if argv is not None else None)
    try:
        log_level: int = args.verbose*10
        print("Log level:", log_level, log_level==logging.DEBUG)
        configure_cli_logging(log_level)
        if args.api:
            api_config = APIConfig(
                host=args.api_host,
                port=args.api_port,
                reload=args.verbose>0,
            )
            return start_api_server(api_config)
        if args.gui:
            gui_config = GUIConfig(
                reload=args.verbose>0,
            )
            return start_gui_window(gui_config)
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
    except Exception as err:
        cli_logger.error(f"Error: {err}")
        return 2
    try:
        command = PipelinePayload(
            request=TranslationRequest(
                text=str(args.text),
                source=LanguageType(args.source.strip().lower()),
                targets=[LanguageType(code.strip().lower()) for code in args.targets.split(",")],
                device=args.device,
            )
        )
        start_time: float = time.perf_counter()
        translators = build_translate_flow(command, cli_logger)
        command: PipelinePayload = translators[0].handle(command)
        elapsed_ms: float = (time.perf_counter() - start_time) * 1000
        cli_logger.info(
            "Translation succeeded: source=%s, results=%d, duration_ms=%.2f",
            command.request.source.value,
            len(command.request.targets),
            elapsed_ms,
        )
    except Exception as err:
        cli_logger.error(f"Error: {err}")
        return 1
    cli_logger.info(f"[{command.request.source.value}] {command.request.text}")
    cli_logger.info("-"*24)
    for entry in command.result.values():
        cli_logger.info(f"[{entry.target.value}] {entry.result}")
    cli_logger.info("-"*24)
    cli_logger.info("Translation batch completed (%d outputs).", len(command.result))
    return 0
