from fastapi.testclient import TestClient

from zabavytranslator.core.models import App, TranslationResult
from zabavytranslator.presentation.api import translation_app
from zabavytranslator.presentation.cli import build_cli_parser, parse_args


def test_api_translate_endpoint_runs_through_stack(monkeypatch):
    def fake_start_translation(command, logger):
        for target in command.request.targets:
            command.result[target] = TranslationResult(
                target=target, result=f"{target.value}:{command.request.text}"
            )
        return command

    monkeypatch.setattr(
        "zabavytranslator.presentation.api.start_translation", fake_start_translation
    )

    client = TestClient(translation_app)
    response = client.post(
        "/translate",
        json={
            "source_text": "hello",
            "source_language": "en",
            "target_languages": ["es", "fr"],
            "device_name": "cpu",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "source_language": "en",
        "results": [
            {"target_language": "es", "translated_text": "es:hello"},
            {"target_language": "fr", "translated_text": "fr:hello"},
        ],
    }


def test_api_index_page_served():
    client = TestClient(translation_app)
    response = client.get("/")
    assert response.status_code == 200
    assert "Zabavy Translator" in response.text


def test_cli_main_flow_translates_and_prints(monkeypatch, capsys):
    def fake_start_translation(command, logger):
        for target in command.request.targets:
            command.result[target] = TranslationResult(target=target, result=f"hola-{target.value}")
        return command

    monkeypatch.setattr(
        "zabavytranslator.presentation.cli.start_translation", fake_start_translation
    )

    app = App(name="zabavytranslator", title="Zabavy Translator")
    parser = build_cli_parser(app)
    exit_code = parse_args(app, parser, ["-t", "hello", "-s", "en", "-l", "es"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "[en] hello" in captured.out
    assert "[es] hola-es" in captured.out
