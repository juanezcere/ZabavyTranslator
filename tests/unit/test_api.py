import pytest
from fastapi.testclient import TestClient

from zabavytranslator.core.models import TranslationResult
from zabavytranslator.presentation.api import translation_app


@pytest.fixture()
def client():
    return TestClient(translation_app)


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_page_returns_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Zabavy Translator" in response.text
    assert 'id="themeToggle"' in response.text


def test_translate_endpoint_returns_results(monkeypatch, client):
    def fake_start_translation(command, logger):
        for target in command.request.targets:
            command.result[target] = TranslationResult(target=target, result=f"hola-{target.value}")
        return command

    monkeypatch.setattr(
        "zabavytranslator.presentation.api.start_translation", fake_start_translation
    )

    response = client.post(
        "/translate",
        json={
            "source_text": "hello",
            "source_language": "en",
            "target_languages": ["es"],
            "device_name": "cpu",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source_language"] == "en"
    assert body["results"] == [{"target_language": "es", "translated_text": "hola-es"}]


def test_translate_endpoint_maps_value_error(monkeypatch, client):
    def fake_start_translation(command, logger):
        raise ValueError("bad input")

    monkeypatch.setattr(
        "zabavytranslator.presentation.api.start_translation", fake_start_translation
    )

    response = client.post(
        "/translate",
        json={"source_text": "hello", "source_language": "en", "target_languages": ["es"]},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "bad input"


def test_translate_endpoint_maps_unhandled_error(monkeypatch, client):
    def fake_start_translation(command, logger):
        raise RuntimeError("boom")

    monkeypatch.setattr(
        "zabavytranslator.presentation.api.start_translation", fake_start_translation
    )

    response = client.post(
        "/translate",
        json={"source_text": "hello", "source_language": "en", "target_languages": ["es"]},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "boom"
