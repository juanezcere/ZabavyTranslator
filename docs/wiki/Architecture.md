# Architecture

Expected architecture follows **Domain-Driven Design (DDD)** and **SOLID**. The dependency rule is enforced: layers depend only on `application/` contracts, and `torch`/`transformers`/Markdown parsing never appear outside `infrastructure/`.

## Layer tree

```
src/zabavytranslator/
  core/            pure domain (no dependencies)
    types.py         Language enum with ISO codes (auto/es/en/fr/de/pt/it)
    models.py        DTOs (TranslationRequest/Result, translated documents)
    exceptions.py    TranslationError, DocumentProcessError
  application/     contracts only
    translator_interface.py   ITranslatorProvider
    document_interface.py     IDocumentProcessor
  services/        orchestration
    translation_service.py    TranslationService
  infrastructure/  implementations
    logging/        logger_config.py   centralized logging
    providers/      hugging_face_provider.py, language_detector.py
    processors/     markdown_processor.py, file_io.py
tests/
  unit/          mocks only, fast
  integration/   real CPU inference + filesystem I/O
```

## Key design decisions

- **DI enforced**: `TranslationService` takes `ITranslatorProvider` and `IDocumentProcessor` injected.
- **Lazy model loading**: `HuggingFaceProvider` initializes the model via an injectable `engine_factory`, so tests never download it.
- **Multilingual single model**: `facebook/nllb-200-distilled-600M` covers `es/en/fr/de/pt/it` with one checkpoint.
- **marko** is used for the Markdown AST; no GFM table parser (downloader is lossy on tables).

## Gotchas

- Package dir and import are `zabavytranslator` (no underscore): `zabavytranslator` not `zabavy_translator`.
- Python is **3.12**, not the 3.10+ suggested elsewhere.
- `transformers` v5 removed the `translation` pipeline; provider drives `AutoModelForSeq2SeqLM` + `AutoTokenizer` directly.