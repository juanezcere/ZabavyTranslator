"""Unit tests for infrastructure/providers/hugging_face_provider.py (TK-009)."""

from torch import Tensor

from zabavytranslator.core.models import TranslationResult
from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.providers.hugging_face_provider import (
    HuggingFaceProvider,
)


class FakeTokenizer:
    def __init__(self, lang_code_to_id: dict[str, int]) -> None:
        self.lang_code_to_id = lang_code_to_id
        self.pad_token_id = 1
        self.bos_token_id = 2
        self.eos_token_id = 3

    def set_src_lang_special_tokens(self, code: str) -> None:
        self.cur_lang_code = code

    def convert_tokens_to_ids(self, token: str) -> int:
        return self.lang_code_to_id.get(token, -1)

    def __call__(self, text: str, **kwargs: object) -> dict[str, Tensor]:
        return {
            "input_ids": Tensor([[101, 102, 103]]),
            "attention_mask": Tensor([[1, 1, 1]]),
        }

    def decode(self, token_ids: Tensor, *, skip_special_tokens: bool = True) -> str:
        del token_ids, skip_special_tokens
        return "Hola mundo"


class FakeModel:
    eval_called = False

    def eval(self) -> None:
        FakeModel.eval_called = True

    def to(self, *_: object) -> "FakeModel":
        return self

    def generate(self, input_ids: Tensor, **kwargs: object) -> Tensor:
        return Tensor([[0, 1, 2]])


def factory():
    return FakeModel(), FakeTokenizer({"spa_Latn": 12, "fra_Latn": 13})


def test_provider_translates_multiple_targets() -> None:
    provider = HuggingFaceProvider(engine_factory=factory)
    result = provider.translate_batch(
        "Hello",
        source_language=Language.ENGLISH,
        target_languages=(Language.SPANISH, Language.FRENCH),
    )
    assert isinstance(result, TranslationResult)
    assert result.source_language is Language.ENGLISH
    assert result.translations[Language.SPANISH] == "Hola mundo"
    assert result.translations[Language.FRENCH] == "Hola mundo"


def test_provider_auto_detects_source_language() -> None:
    provider = HuggingFaceProvider(engine_factory=factory)
    result = provider.translate_batch(
        "El perro y el gato corren",
        source_language=Language.AUTO,
        target_languages=(Language.SPANISH,),
    )
    assert result.source_language is Language.SPANISH


def test_provider_lazy_loads_engine() -> None:
    provider = HuggingFaceProvider(engine_factory=factory)
    assert not provider._loaded
    provider.translate_batch(
        "Hello",
        source_language=Language.ENGLISH,
        target_languages=(Language.SPANISH,),
    )
    assert provider._loaded
    assert provider._model is not None
    assert provider._tokenizer is not None


def test_failure_in_one_target_does_not_stop_others() -> None:
    class RaisesOnGenerateModel(FakeModel):
        def generate(self, input_ids: Tensor, **kwargs: object) -> Tensor:
            raise RuntimeError("boom")

    provider = HuggingFaceProvider(
        engine_factory=lambda: (RaisesOnGenerateModel(), FakeTokenizer({"spa_Latn": 1, "fra_Latn": 2}))
    )
    result = provider.translate_batch(
        "Hello",
        source_language=Language.ENGLISH,
        target_languages=(Language.SPANISH, Language.FRENCH),
    )
    assert result.translations == {}


def test_metadata() -> None:
    provider = HuggingFaceProvider()
    assert provider.model_id == "facebook/nllb-200-distilled-600M"