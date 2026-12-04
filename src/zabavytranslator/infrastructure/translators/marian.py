import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
from zabavytranslator.domain.enums import LanguageType
from zabavytranslator.domain.ports import TextTranslator


class MarianSeq2SeqTranslator(TextTranslator):
    def __init__(self, model_name: str, device: str | None = None) -> None:
        self.model_name: str = model_name
        self.device: str = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name).to(self.device)

    def translate(self, text: str) -> str:
        encoded_inputs = self.tokenizer(
            text,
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
        return translated_text


def build_marian_translator(
    source_language: LanguageType,
    target_language: LanguageType,
    device_name: str | None,
) -> TextTranslator:
    model_identifier: str = f"Helsinki-NLP/opus-mt-{source_language.value}-{target_language.value}"
    return MarianSeq2SeqTranslator(
        model_name=model_identifier,
        device=device_name,
    )
