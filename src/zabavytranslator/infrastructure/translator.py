from typing import Any

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import TranslationPayload, TranslatorConfig
from zabavytranslator.core.ports import ICommand


class TextTranslatorCommand(ICommand):
    def __init__(self, config: TranslatorConfig, payload: TranslationPayload):
        self.target: LanguageType = config.target
        self.model: Any = config.model
        self.tokenizer: Any = config.tokenizer
        self.device: str = config.device
        self.payload: TranslationPayload = payload

    def translate_text(self, text: str) -> str:
        encoded_inputs = self.tokenizer(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        ).to(self.device)
        generated_tokens = self.model.generate(**encoded_inputs)
        return self.tokenizer.decode(
            generated_tokens[0],
            skip_special_tokens=True,
        )

    def execute(self) -> None:
        self.payload.result[self.target].result += self.translate_text(self.payload.request.text)
