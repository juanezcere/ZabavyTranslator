import logging

from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel, Field

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import TranslationPayload, TranslationRequest
from zabavytranslator.infrastructure.shared import (configure_logging, start_translation,
                                                    time_counter)

api_logger: logging.Logger = logging.getLogger("zabavytranslator.api")


class TranslationRequestDTO(BaseModel):
    source_text: str = Field(..., min_length=1)
    source_language: LanguageType = LanguageType.English
    target_languages: list[LanguageType] = Field(..., min_length=1)
    device_name: str | None = None


class TranslationResultItemDTO(BaseModel):
    target_language: LanguageType
    translated_text: str


class TranslationResponseDTO(BaseModel):
    source_language: LanguageType
    results: list[TranslationResultItemDTO]

configure_logging(api_logger)
translation_app: FastAPI = FastAPI(
    title="ZabavyTranslator API",
    version="0.1.0",
)


@time_counter(logger=api_logger)
def start_api_translation(args: TranslationRequestDTO) -> TranslationResponseDTO:
    api_logger.info("Creating translation request.")
    command = TranslationPayload(
        request=TranslationRequest(
            text=args.source_text,
            source=args.source_language,
            targets=args.target_languages,
            device=args.device_name,
        )
    )
    start_translation(command, api_logger)
    response_items: list[TranslationResultItemDTO] = [
        TranslationResultItemDTO(
            target_language=entry.target.value,
            translated_text=entry.result,
        )
        for entry in command.result.values()
    ]
    return TranslationResponseDTO(
        source_language=command.request.source.value,
        results=response_items,
    )


@translation_app.middleware("http")
async def log_http_requests(request: Request, call_next):
    client_host: str = request.client.host if request.client else "unknown"
    api_logger.debug(
        "Incoming request: method=%s path=%s client=%s",
        request.method,
        request.url.path,
        client_host,
    )
    response = await call_next(request)
    api_logger.info(
        "Completed request: method=%s path=%s status=%d",
        request.method,
        request.url.path,
        response.status_code,
    )
    return response


@translation_app.get("/health", status_code=status.HTTP_200_OK)
def health_check() -> dict[str, str]:
    api_logger.debug("Health check requested.")
    return {"status": "ok"}


@translation_app.post("/translate", response_model=TranslationResponseDTO, status_code=status.HTTP_200_OK)
async def translate_text_endpoint(payload: TranslationRequestDTO) -> TranslationResponseDTO:
    try:
        return start_api_translation(payload)
    except ValueError as validation_error:
        api_logger.warning(
            "Invalid translation payload/command: %s", validation_error)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(validation_error)
        ) from validation_error
    except Exception as execution_error:
        api_logger.exception(
            "Unhandled error during batch translation: %s", execution_error)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(execution_error)
        ) from execution_error
