import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import TranslationPayload, TranslationRequest, TranslationResult
from zabavytranslator.presentation.gui import MainWindow, TranslationWorker, start_gui_window


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app
    app.quit()


@pytest.fixture()
def window(qapp):
    win = MainWindow("ZabavyTranslator", "Zabavy Translator")
    yield win
    win.close()


def test_main_window_builds_defaults(window):
    assert window.windowTitle() == "Zabavy Translator"
    assert window.source_input.currentText() == "en"
    assert window.targets_input.text() == "es"
    assert window.device_input.text() == "cpu"
    assert window.status_label.text() == "Ready"
    assert window.translate_button.isEnabled() is True
    assert window.output.isReadOnly() is True


def test_on_translate_warns_when_text_missing(window, monkeypatch):
    warnings = {}

    def fake_warning(parent, title, message):
        warnings["title"] = title
        warnings["message"] = message
        return 0

    monkeypatch.setattr("zabavytranslator.presentation.gui.QMessageBox.warning", fake_warning)
    called = {"started": False}
    monkeypatch.setattr(
        window, "_start_translation", lambda payload: called.__setitem__("started", True)
    )

    window.text_input.setPlainText("   ")
    window._on_translate()

    assert warnings["message"] == "Input text is required."
    assert called["started"] is False


def test_on_translate_warns_when_targets_missing(window, monkeypatch):
    warnings = {}

    def fake_warning(parent, title, message):
        warnings["message"] = message
        return 0

    monkeypatch.setattr("zabavytranslator.presentation.gui.QMessageBox.warning", fake_warning)
    monkeypatch.setattr(window, "_start_translation", lambda payload: None)

    window.text_input.setPlainText("hello")
    window.targets_input.setText(" , ")
    window._on_translate()

    assert warnings["message"] == "At least one target language is required."


def test_on_translate_warns_on_invalid_language(window, monkeypatch):
    warnings = {}

    def fake_warning(parent, title, message):
        warnings["message"] = message
        return 0

    monkeypatch.setattr("zabavytranslator.presentation.gui.QMessageBox.warning", fake_warning)
    monkeypatch.setattr(window, "_start_translation", lambda payload: None)

    window.text_input.setPlainText("hello")
    window.targets_input.setText("xx")
    window._on_translate()

    assert "Invalid language selection" in warnings["message"]


def test_on_translate_starts_worker_with_payload(window, monkeypatch):
    captured = {}
    monkeypatch.setattr(
        window, "_start_translation", lambda payload: captured.setdefault("payload", payload)
    )

    window.text_input.setPlainText("hello")
    window.source_input.setCurrentText("en")
    window.targets_input.setText("es, fr")
    window.device_input.setText("cpu")
    window._on_translate()

    payload = captured["payload"]
    assert payload.request.text == "hello"
    assert payload.request.source == LanguageType.English
    assert payload.request.targets == [LanguageType.Spanish, LanguageType.French]
    assert payload.request.device == "cpu"


def test_on_finished_renders_results(window):
    payload = TranslationPayload(
        request=TranslationRequest(
            text="hello", source=LanguageType.English, targets=[LanguageType.Spanish]
        ),
        result={
            LanguageType.Spanish: TranslationResult(target=LanguageType.Spanish, result="hola")
        },
    )

    window._on_finished(payload)

    assert "[en] hello" in window.output.toPlainText()
    assert "[es] hola" in window.output.toPlainText()
    assert window.status_label.text() == "Done"


def test_on_failed_shows_error(window, monkeypatch):
    errors = {}

    def fake_critical(parent, title, message):
        errors["title"] = title
        errors["message"] = message
        return 0

    monkeypatch.setattr("zabavytranslator.presentation.gui.QMessageBox.critical", fake_critical)

    window._on_failed("boom")

    assert window.status_label.text() == "Error"
    assert errors["message"] == "boom"


def test_on_thread_finished_resets_state(window):
    window.worker_thread = object()
    window.worker = object()
    window.translate_button.setEnabled(False)

    window._on_thread_finished()

    assert window.worker_thread is None
    assert window.worker is None
    assert window.translate_button.isEnabled() is True


def test_translation_worker_emits_finished(monkeypatch):
    payload = TranslationPayload(
        request=TranslationRequest(
            text="hello", source=LanguageType.English, targets=[LanguageType.Spanish]
        )
    )

    def fake_start_translation(command, logger):
        command.result[LanguageType.Spanish] = TranslationResult(
            target=LanguageType.Spanish, result="hola"
        )
        return command

    monkeypatch.setattr(
        "zabavytranslator.presentation.gui.start_translation", fake_start_translation
    )

    worker = TranslationWorker(payload)
    captured = {}
    worker.finished.connect(lambda result: captured.setdefault("payload", result))
    worker.failed.connect(lambda message: captured.setdefault("error", message))
    worker.run()

    assert "error" not in captured
    assert captured["payload"].result[LanguageType.Spanish].result == "hola"


def test_translation_worker_emits_failed(monkeypatch):
    payload = TranslationPayload(
        request=TranslationRequest(
            text="hello", source=LanguageType.English, targets=[LanguageType.Spanish]
        )
    )

    def fake_start_translation(command, logger):
        raise RuntimeError("model error")

    monkeypatch.setattr(
        "zabavytranslator.presentation.gui.start_translation", fake_start_translation
    )

    worker = TranslationWorker(payload)
    captured = {}
    worker.finished.connect(lambda result: captured.setdefault("payload", result))
    worker.failed.connect(lambda message: captured.setdefault("error", message))
    worker.run()

    assert "payload" not in captured
    assert captured["error"] == "model error"


def test_start_gui_window_creates_app_and_shows_window(monkeypatch):
    created = {}

    class FakeApp:
        @staticmethod
        def instance():
            return None

        def __init__(self, args):
            created["args"] = args

        def exec(self):
            created["exec"] = True
            return 0

    class FakeWindow:
        def __init__(self, name, title):
            created["name"] = name
            created["title"] = title

        def show(self):
            created["shown"] = True

    monkeypatch.setattr("zabavytranslator.presentation.gui.QApplication", FakeApp)
    monkeypatch.setattr("zabavytranslator.presentation.gui.MainWindow", FakeWindow)

    result = start_gui_window("ZabavyTranslator", "Zabavy Translator", log_level=10)

    assert result == 0
    assert created["args"] == []
    assert created["name"] == "ZabavyTranslator"
    assert created["title"] == "Zabavy Translator"
    assert created["shown"] is True
    assert created["exec"] is True
