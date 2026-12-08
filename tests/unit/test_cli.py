import argparse
import logging

import pytest

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import App
from zabavytranslator.presentation.cli import (
    APIConfig,
    build_cli_parser,
    parse_args,
    start_cli_translation,
    validate_args,
)


def make_app() -> App:
    return App(name="zabavytranslator", title="Zabavy", description="desc")


def test_build_cli_parser_defaults():
    parser = build_cli_parser(make_app())
    args = parser.parse_args(["-t", "hello", "-l", "es"])

    assert args.text == "hello"
    assert args.targets == "es"
    assert args.source == "en"
    assert args.api is False
    assert args.gui is False
    assert args.verbose == 0


def test_validate_args_requires_text_or_file():
    args = argparse.Namespace(text=None, file=None, targets="es", source="en", device=None)
    with pytest.raises(ValueError, match="TEXT and FILE"):
        validate_args(args)


def test_validate_args_requires_targets():
    args = argparse.Namespace(text="hello", file=None, targets=None, source="en", device=None)
    with pytest.raises(ValueError, match="target language"):
        validate_args(args)


def test_start_cli_translation_builds_payload_and_calls_service(monkeypatch):
    captured = {}

    def fake_start_translation(command, logger):
        captured["command"] = command
        captured["logger_name"] = logger.name
        return command

    monkeypatch.setattr(
        "zabavytranslator.presentation.cli.start_translation", fake_start_translation
    )

    args = argparse.Namespace(text="hello", source="en", targets="es,fr", device="cpu")
    payload = start_cli_translation(args)

    assert payload.request.text == "hello"
    assert payload.request.source == LanguageType.English
    assert payload.request.targets == [LanguageType.Spanish, LanguageType.French]
    assert payload.request.device == "cpu"
    assert captured["logger_name"] == "zabavytranslator.cli"


def test_parse_args_returns_2_on_validation_error():
    app = make_app()
    parser = build_cli_parser(app)
    exit_code = parse_args(app, parser, ["-t", "hello"])
    assert exit_code == 2


def test_parse_args_api_mode_starts_server(monkeypatch):
    app = make_app()
    parser = build_cli_parser(app)
    called = {}

    def fake_start_api_server(config: APIConfig):
        called["config"] = config
        return 0

    monkeypatch.setattr("zabavytranslator.presentation.cli.start_api_server", fake_start_api_server)
    exit_code = parse_args(app, parser, ["--api", "--host", "0.0.0.0", "--port", "9000"])

    assert exit_code == 0
    assert called["config"].host == "0.0.0.0"
    assert called["config"].port == 9000
    assert called["config"].log_level == 0


def test_parse_args_verbose_sets_debug(monkeypatch):
    app = make_app()
    parser = build_cli_parser(app)
    cli_logger = logging.getLogger("zabavytranslator.cli")
    cli_logger.setLevel(logging.INFO)

    def fake_start_api_server(config: APIConfig):
        return 0

    monkeypatch.setattr("zabavytranslator.presentation.cli.start_api_server", fake_start_api_server)
    exit_code = parse_args(app, parser, ["--api", "-v"])

    assert exit_code == 0
    assert cli_logger.level == 10
