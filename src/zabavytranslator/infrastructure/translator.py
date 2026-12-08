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

    def execute(self) -> None:
        encoded_inputs = self.tokenizer(
            self.payload.request.text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        ).to(self.device)
        generated_tokens = self.model.generate(**encoded_inputs)
        translated_text: str = self.tokenizer.decode(
            generated_tokens[0],
            skip_special_tokens=True,
        )
        self.payload.result[self.target].result += translated_text
