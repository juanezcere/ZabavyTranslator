from zabavytranslator.core.enums import DeviceType, LanguageType
from zabavytranslator.core.models import (
    App,
    TranslationPayload,
    TranslationRequest,
    TranslationResult,
    TranslatorConfig,
)


def test_language_type_values():
    assert LanguageType.English.value == "en"
    assert LanguageType.Spanish.value == "es"
    assert LanguageType.Auto.value == "auto"


def test_device_type_values():
    assert DeviceType.AUTO.value == "auto"
    assert DeviceType.CPU.value == "cpu"
    assert DeviceType.GPU.value == "cuda"


def test_app_defaults():
    app = App(name="app", title="Title")
    assert app.version == "0.1.0"
    assert app.environment == "dev"
    assert app.path == "./data/"


def test_translation_request_defaults():
    request = TranslationRequest()
    assert request.text == ""
    assert request.source == LanguageType.English
    assert request.targets == []
    assert request.device is None
    assert request.file_path is None
    assert request.output_dir is None
    assert request.override is False


def test_translation_payload_holds_results():
    request = TranslationRequest(
        text="hola", source=LanguageType.Spanish, targets=[LanguageType.English]
    )
    payload = TranslationPayload(request=request)
    payload.result[LanguageType.English] = TranslationResult(
        target=LanguageType.English, result="hello"
    )

    assert payload.request.text == "hola"
    assert payload.result[LanguageType.English].result == "hello"


def test_translator_config_defaults():
    config = TranslatorConfig(target=LanguageType.French)
    assert config.model is None
    assert config.tokenizer is None
    assert config.device == "cpu"
