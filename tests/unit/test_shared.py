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
