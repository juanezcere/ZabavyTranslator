import logging

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import PipelinePayload, TranslationResult
from zabavytranslator.core.ports import AbstractHandler, IHandler


class MLOpusTranslatorHandler(AbstractHandler):
    def __init__(self, source_language: LanguageType = LanguageType.English, target_language: LanguageType = LanguageType.English, device: str | None = None, next_handler: IHandler | None = None) -> None:
        super().__init__(next_handler=next_handler)
        self.source_language: LanguageType = source_language
        self.target_language: LanguageType = target_language
        self.model_name: str = f"Helsinki-NLP/opus-mt-{source_language.value}-{target_language.value}"
        self.device: str = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name).to(self.device)

    def _run(self, payload: PipelinePayload) -> PipelinePayload:
        encoded_inputs = self.tokenizer(
            payload.request.text,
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
        if self.target_language in payload.result:
            payload.result[self.target_language].result += translated_text
        else:
            payload.result[self.target_language] = TranslationResult(
                target=self.target_language,
                result=translated_text,
            )
        return payload


def build_translate_flow(payload: PipelinePayload, logger: logging.Logger) -> list[IHandler]:
    translators: list[IHandler] = []
    for i, target_language in enumerate(payload.request.targets):
        logger.info(f"Creating translator '{payload.request.source}' => '{target_language}'.")
        translator = MLOpusTranslatorHandler(source_language=payload.request.source, target_language=target_language)
        if i > 0:
            translators[i-1].set_next(translator)
        translators.append(translator)
        payload.result[target_language] = TranslationResult(
            target=target_language,
            result="",
        )
    return translators
