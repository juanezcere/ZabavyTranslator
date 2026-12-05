import logging
import sys
import time

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import PipelinePayload, TranslationRequest
from zabavytranslator.infrastructure.mlopus import build_translate_flow

api_logger: logging.Logger = logging.getLogger("zabavytranslator.api")


def configure_api_logging(log_level: int = logging.INFO) -> logging.Logger:
    api_logger.setLevel(log_level)
    api_logger.propagate = False
    if not api_logger.handlers:
        stderr_handler: logging.StreamHandler = logging.StreamHandler(stream=sys.stderr)
        log_formatter: logging.Formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        stderr_handler.setFormatter(log_formatter)
        api_logger.addHandler(stderr_handler)
    api_logger.setLevel(log_level)
    return api_logger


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


configure_api_logging()
translation_app: FastAPI = FastAPI(
    title="ZabavyTranslator API",
    version="0.1.0",
)


@translation_app.middleware("http")
async def log_http_requests(request: Request, call_next):
    start_time: float = time.perf_counter()
    client_host: str = request.client.host if request.client else "unknown"
    api_logger.debug(
        "Incoming request: method=%s path=%s client=%s",
        request.method,
        request.url.path,
        client_host,
    )
    response = await call_next(request)
    elapsed_ms: float = (time.perf_counter() - start_time) * 1000
    api_logger.info(
        "Completed request: method=%s path=%s status=%d duration_ms=%.2f",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


@translation_app.get("/health")
def health_check() -> dict[str, str]:
    api_logger.debug("Health check requested.")
    return {"status": "ok"}


@translation_app.post("/translate", response_model=TranslationResponsePayload)
async def translate_text_endpoint(payload: TranslationPayload) -> TranslationResponsePayload:
    target_codes: list[str] = [target.value for target in payload.target_languages]
    api_logger.info(
        "POST /translate received: source=%s, targets=%s, chars=%d, device=%s",
        payload.source_language.value,
        target_codes,
        len(payload.source_text),
        payload.device_name or "auto",
    )
    command = PipelinePayload(
        request=TranslationRequest(
            text=payload.source_text,
            source=payload.source_language,
            targets=payload.target_languages,
            device=payload.device_name,
        )
    )
    start_time: float = time.perf_counter()
    try:
        translators = build_translate_flow(command, api_logger)
        command = translators[0].handle(command)
    except ValueError as validation_error:
        api_logger.warning("Invalid translation payload/command: %s", validation_error)
        raise HTTPException(status_code=400, detail=str(validation_error)) from validation_error
    except Exception as execution_error:
        api_logger.exception("Unhandled error during batch translation: %s", execution_error)
        raise HTTPException(status_code=500, detail=str(execution_error)) from execution_error

    elapsed_ms: float = (time.perf_counter() - start_time) * 1000
    api_logger.info(
        "POST /translate succeeded: source=%s, results=%d, duration_ms=%.2f",
        command.request.source.value,
        len(command.request.targets),
        elapsed_ms,
    )

    response_items: list[TranslationResultItem] = [
        TranslationResultItem(
            target_language=entry.target.value,
            translated_text=entry.result,
        )
        for entry in command.result.values()
    ]

    return TranslationResponsePayload(
        source_language=command.request.source.value,
        results=response_items,
    )
