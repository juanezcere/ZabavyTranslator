from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import TranslationPayload, TranslationRequest
from zabavytranslator.infrastructure.shared import start_translation
from zabavytranslator.logger import configure_logging


def test_real_translation_en_to_es(tmp_path):
    logger = configure_logging("zabavytranslator.integration", path=tmp_path)
    payload = TranslationPayload(
        request=TranslationRequest(
            text="Hello world",
            source=LanguageType.English,
            targets=[LanguageType.Spanish],
            device="cpu",
        )
    )

    result = start_translation(payload, logger)

    translated = result.result[LanguageType.Spanish].result.strip()
    assert translated
    assert translated.lower() != "hello world"
