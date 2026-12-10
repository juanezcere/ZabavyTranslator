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
    assert args.override is False
    assert args.output is None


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

    args = argparse.Namespace(
        text="hello", source="en", targets="es,fr", device="cpu", override=False
    )
    payload = start_cli_translation(args)

    assert payload.request.text == "hello"
    assert payload.request.source == LanguageType.English
    assert payload.request.targets == [LanguageType.Spanish, LanguageType.French]
    assert payload.request.device == "cpu"
    assert payload.request.override is False
    assert captured["logger_name"] == "zabavytranslator.cli"


def test_parse_args_returns_2_on_validation_error():
    app = make_app()
    parser = build_cli_parser(app)
    exit_code = parse_args(app, parser, ["-t", "hello"])
    assert exit_code == 2


def test_validate_args_requires_output_for_file(tmp_path):
    source = tmp_path / "note.txt"
    source.write_text("hello", encoding="utf-8")
    args = argparse.Namespace(
        text=None, file=str(source), targets="es", source="en", device=None, output=None
    )
    with pytest.raises(ValueError, match="Output directory"):
        validate_args(args)


def test_validate_args_rejects_unsupported_extension(tmp_path):
    source = tmp_path / "note.pdf"
    source.write_text("hello", encoding="utf-8")
    args = argparse.Namespace(
        text=None, file=str(source), targets="es", source="en", device=None, output=str(tmp_path)
    )
    with pytest.raises(ValueError, match="Unsupported file type"):
        validate_args(args)


def test_parse_args_file_mode_calls_file_translation(monkeypatch, tmp_path, capsys):
    app = make_app()
    parser = build_cli_parser(app)
    source = tmp_path / "note.txt"
    source.write_text("hello", encoding="utf-8")
    output = tmp_path / "out"
    called = {}

    def fake_start_file_translation(**kwargs):
        called.update(kwargs)
        return {LanguageType.Spanish: output / "note.es.txt"}

    monkeypatch.setattr(
        "zabavytranslator.presentation.cli.start_file_translation", fake_start_file_translation
    )

    exit_code = parse_args(
        app, parser, ["-f", str(source), "-l", "es", "-o", str(output), "--override"]
    )

    assert exit_code == 0
    assert called["source_path"] == source.resolve()
    assert called["output_dir"] == output.resolve()
    assert called["override"] is True
    assert "[es]" in capsys.readouterr().out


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
    assert called["config"].log_level == 30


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
    assert all(handler.level == 10 for handler in cli_logger.handlers)
