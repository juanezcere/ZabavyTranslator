from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import (
    TranslationPayload,
    TranslationRequest,
    TranslationResult,
    TranslatorConfig,
)
from zabavytranslator.infrastructure.translator import TextTranslatorCommand


class FakeTensor(dict):
    def to(self, device):
        self.device = device
        return self


class FakeTokenizer:
    def __init__(self):
        self.calls = []
        self.decoded = []

    def __call__(self, text, return_tensors=None, padding=None, truncation=None, max_length=None):
        self.calls.append(
            {
                "text": text,
                "return_tensors": return_tensors,
                "padding": padding,
                "truncation": truncation,
                "max_length": max_length,
            }
        )
        return FakeTensor()

    def decode(self, tokens, skip_special_tokens=True):
        self.decoded.append({"tokens": tokens, "skip_special_tokens": skip_special_tokens})
        return "texto traducido"


class FakeModel:
    def __init__(self):
        self.generate_calls = []

    def generate(self, **inputs):
        self.generate_calls.append(inputs)
        return [["token-a", "token-b"]]


def test_text_translator_execute_writes_result():
    payload = TranslationPayload(
        request=TranslationRequest(
            text="hello", source=LanguageType.English, targets=[LanguageType.Spanish]
        ),
        result={LanguageType.Spanish: TranslationResult(target=LanguageType.Spanish, result="")},
    )
    tokenizer = FakeTokenizer()
    model = FakeModel()
    config = TranslatorConfig(
        target=LanguageType.Spanish, model=model, tokenizer=tokenizer, device="cpu"
    )
    translator = TextTranslatorCommand(config, payload)

    translator.execute()

    assert payload.result[LanguageType.Spanish].result == "texto traducido"
    assert tokenizer.calls[0]["text"] == "hello"
    assert tokenizer.calls[0]["max_length"] == 512
    assert model.generate_calls
    assert tokenizer.decoded == [{"tokens": ["token-a", "token-b"], "skip_special_tokens": True}]


def test_text_translator_translate_text_returns_value():
    payload = TranslationPayload(
        result={LanguageType.Spanish: TranslationResult(target=LanguageType.Spanish, result="")}
    )
    translator = TextTranslatorCommand(
        TranslatorConfig(
            target=LanguageType.Spanish, model=FakeModel(), tokenizer=FakeTokenizer(), device="cpu"
        ),
        payload,
    )
    assert translator.translate_text("hello") == "texto traducido"
