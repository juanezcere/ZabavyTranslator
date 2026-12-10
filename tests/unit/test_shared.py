import logging

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import TranslationPayload, TranslationRequest, TranslationResult
from zabavytranslator.infrastructure import shared
from zabavytranslator.infrastructure.shared import start_translation, time_counter


def test_time_counter_logs_execution_time(caplog):
    logger = logging.getLogger("zabavytranslator.test.timer")
    logger.setLevel(logging.INFO)

    @time_counter(logger)
    def work(value):
        return value * 2

    with caplog.at_level(logging.INFO, logger="zabavytranslator.test.timer"):
        result = work(3)

    assert result == 6
    assert any("work executed in" in record.message for record in caplog.records)


def test_start_translation_uses_factory_and_executes_translators(monkeypatch):
    payload = TranslationPayload(
        request=TranslationRequest(
            text="hello",
            source=LanguageType.English,
            targets=[LanguageType.Spanish, LanguageType.French],
            device="cpu",
        )
    )
    created = []
    executed = []

    class FakeConfig:
        def __init__(self, target):
            self.target = target

    class FakeTranslator:
        def __init__(self, config, payload):
            self.config = config
            self.payload = payload
            created.append((config.target, payload.request.source))

        def execute(self):
            executed.append(self.config.target)
            self.payload.result[self.config.target] = TranslationResult(
                target=self.config.target,
                result=f"translated-{self.config.target.value}",
            )

    monkeypatch.setattr(
        shared.TranslationModelFactory,
        "create",
        staticmethod(
            lambda source_language, target_language, device_name: FakeConfig(target_language)
        ),
    )
    monkeypatch.setattr(shared, "TextTranslatorCommand", FakeTranslator)

    logger = logging.getLogger("zabavytranslator.test.shared")
    result = start_translation(payload, logger)

    assert result is payload
    assert created == [
        (LanguageType.Spanish, LanguageType.English),
        (LanguageType.French, LanguageType.English),
    ]
    assert executed == [LanguageType.Spanish, LanguageType.French]
    assert payload.result[LanguageType.Spanish].result == "translated-es"
    assert payload.result[LanguageType.French].result == "translated-fr"


def test_start_file_translation_creates_model_once_per_target(monkeypatch, tmp_path):
    source = tmp_path / "note.txt"
    source.write_text("Hello world.\n\nSecond paragraph.", encoding="utf-8")
    output_dir = tmp_path / "out"
    created = []
    translated = []

    class FakeConfig:
        def __init__(self, target):
            self.target = target

    class FakeTranslator:
        def __init__(self, config, payload):
            self.config = config
            self.payload = payload

        def translate_text(self, text):
            translated.append((self.config.target, text))
            return f"[{self.config.target.value}]{text}"

    monkeypatch.setattr(
        shared.TranslationModelFactory,
        "create",
        staticmethod(
            lambda source_language, target_language, device_name: (
                created.append(target_language) or FakeConfig(target_language)
            )
        ),
    )
    monkeypatch.setattr(shared, "TextTranslatorCommand", FakeTranslator)

    logger = logging.getLogger("zabavytranslator.test.file")
    outputs = shared.start_file_translation(
        source_path=source,
        output_dir=output_dir,
        source_language=LanguageType.English,
        targets=[LanguageType.Spanish, LanguageType.French],
        device="cpu",
        override=False,
        logger=logger,
    )

    assert created == [LanguageType.Spanish, LanguageType.French]
    assert len([t for t in translated if t[0] == LanguageType.Spanish]) >= 1
    assert len([t for t in translated if t[0] == LanguageType.French]) >= 1
    assert outputs[LanguageType.Spanish].read_text(encoding="utf-8").startswith("[es]")
    assert outputs[LanguageType.French].exists()
