from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from zabavytranslator.domain.enums import LanguageType


class TranslationPayload(BaseModel):
    source_text: str = Field(..., min_length=1)
    source_language: LanguageType = LanguageType.English
    target_languages: list[LanguageType] = Field(..., min_length=1)
    device_name: str | None = None


class TranslationResultItem(BaseModel):
    target_language: LanguageType
    translated_text: str


class TranslationResponsePayload(BaseModel):
    source_language: LanguageType
    results: list[TranslationResultItem]


translation_app: FastAPI = FastAPI(
    title="ZabavyTranslator API",
    version="0.1.0",
)


@translation_app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@translation_app.post("/translate", response_model=TranslationResponsePayload)
def translate_text_endpoint(payload: TranslationPayload) -> TranslationResponsePayload:
    if not payload.source_text.strip():
        raise HTTPException(status_code=400, detail="source_text cannot be blank.")

    # Aquí delegas a tu servicio de application/ que usa MarianSeq2SeqTranslator
    response_items: list[TranslationResultItem] = []
    for target_language in payload.target_languages:
        if target_language == payload.source_language:
            continue
        response_items.append(
            TranslationResultItem(
                target_language=target_language,
                translated_text="",
            )
        )

    return TranslationResponsePayload(
        source_language=payload.source_language,
        results=response_items,
    )
