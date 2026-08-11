# Zabavy Translator — Backlog

Generated: 2026-08-07 | Last updated: 2026-08-07

## How to use this file

- `[ ]` — pending | `[~]` — in progress | `[x]` — done
- To resume: go to **Resume here** and continue with that task. Do not
  re-analyze the whole project; read the task and its dependencies only.
- Update this file as work progresses: mark tasks done, add notes, and move
  **Resume here** forward.
- Project conventions: see `AGENTS.md`. Design spec: `DESCRIPTION.md`
  (requirements REQ-01…10, SOLID architecture).

## Status

- Total tasks: 17
- Done: 17 | In progress: 0 | Pending: 0

## Resume

Start with: **All tasks complete**

## Phases

### Phase 1: Project setup

- [x] TK-001 Scaffold dependencies and dev tooling
  - **Description**: Add the runtime and dev dependencies the project needs
    via `uv add`/`uv sync` (pyproject, not requirements.txt): `torch`, `transformers`,
    a markdown AST parser (`mistletoe` or `marko`), and dev tools `pytest`,
    `pytest-cov`, and a linter (`ruff`). Confirm Python 3.12 in environment.
  - **Depends on**: none
  - **Definition of done**: `uv run pytest` collects an empty/dummy suite
    successfully and `uv run ruff check .` runs without errors; packages pinned
    in `pyproject.toml`.
  - **Notes**: DECIDED: markdown parser = **marko** (v2.2.3). Runtime deps: `marko`.
    Dev deps added: `ruff`, `pytest`, `pytest-cov`. Linter chosen: **ruff**.
    `pyproject.toml` includes `[tool.ruff]` (py312, line-length 100) and
    `[tool.pytest.ini_options]`.
    Hugging Face models download to the HF cache on first use.
    TORCH_INSTALLED: `torch>=2.13.0+cpu` (CPU-only) added in TK-002 via
    `[[tool.uv.index]]` pointing to `https://download.pytorch.org/whl/cpu`,
    plus `--index-strategy unsafe-best-match`. This covers the engine's torch
    need (REQ-002); transformers/model still pending in TK-009.

- [x] TK-002 Configure linter, formatter, and coverage baseline
  - **Description**: Add `ruff` + `pytest-cov` config to `pyproject.toml`
    (line length, strict typing-friendly rules, test paths `tests/unit`,
    `tests/integration`, 80% coverage target). Add `.env.example` with
    `LOG_LEVEL`.
  - **Depends on**: TK-001
  - **Definition of done**: `uv run pytest --cov` reports a valid baseline and
    `uv run ruff check` is configurable; `.env.example` exists.
  - **Notes**: DONE. Linter = **ruff** (config `[tool.ruff]` py312,
    line-length 100). Coverage config in `[tool.coverage]` with
    `fail_under = 80` enforced locally by `pytest --cov`. `.env.example`
    created with `LOG_LEVEL`. `.gitignore` updated to protect `.env*`,
    coverage artifacts, caches, and HF cache `.cache/huggingface/`.

### Phase 2: Core domain and application contracts (REQ-01, REQ-08, REQ-09)

- [x] TK-003 Add `Language` enum in `core/types.py`
  - **Description**: Implement `Language` enum mapping ISO codes: AUTO="auto",
    SPANISH="es", ENGLISH="en", FRENCH="fr", GERMAN="de", PORTUGUESE="pt",
    ITALIAN="it". Strict typing, snake_case.
  - **Depends on**: TK-001
  - **Definition of done**: Unit tests in `tests/unit/test_types.py` pass
    (enum values, ISO codes, round-trip by code).
  - **Notes**: File path is `core/types.py` — the real package is
    `zabavytranslator` (no underscore), not the `zabavy_translator` shown in
    DESCRIPTION.md §7.

- [x] TK-004 Add DTOs and data models in `core/models.py`
  - **Description**: Define immutable DTOs: a translation result holding
    `dict[Language, str]` (REQ-003), an output document DTO carrying resolved
    source language, and structures for the translation request. Strict typing.
  - **Depends on**: TK-003
  - **Definition of done**: Unit tests in `tests/unit/test_models.py` pass;
    DTOs are validated and type-safe (no `Any` without justification).
  - **Notes**: Keep DTOs in `core/` pure domain — no infra imports.

- [x] TK-005 Add domain exceptions in `core/exceptions.py`
  - **Description**: Implement error hierarchy: base `ZabavyError` plus
    `TranslationError` and `DocumentProcessError` (REQ-007).
  - **Depends on**: TK-004
  - **Definition of done**: Unit tests in `tests/unit/test_models.py` (or a
    dedicated `test_exceptions.py`) verify the exceptions raise and carry
    descriptive messages.
  - **Notes**: Exceptions live in `core/exceptions.py` per AGENTS.md layout.

- [x] TK-006 Define `ITranslatorProvider` interface in `application/translator_interface.py`
  - **Description**: Abstract contract for translation providers, designed for
    DI (REQ-001, REQ-002). Method(s) must support multi-target translation
    returning a per-language result dict and must not force implementers to
    know markdown or storage.
  - **Depends on**: TK-004
  - **Definition of done**: Contract exists as an abstract interface; unit tests
    with a small mock implementation in `tests/unit/test_translation_service.py`
    (or a stub in tests) verify it can be substituted (LSP).
  - **Notes**: Interface Segregation — keep it small and specific.

- [x] TK-007 Define `IDocumentProcessor` interface in `application/document_interface.py`
  - **Description**: Define contract for document processors (parse → translate
    text nodes → rebuild), enabling DI and new formats via OCP (REQ-001,
    REQ-005).
  - **Depends on**: TK-004
  - **Definition of done**: Abstract interface defined; verified substitutable
    via a mock/test stub.
  - **Notes**: Keep markdown specifics OUT of the interface.

### Phase 3: Logging (REQ-008, REQ-009)

- [x] TK-008 Implement centralized logger config in `infrastructure/logging/logger_config.py`
  - **Description**: Central configuration with formatter
    `[Timestamp][Level][Module]`. Global level driven by `LOG_LEVEL` env var.
    `core/` never configures handlers (REQ-009). Modules use
    `logging.getLogger(__name__)`.
  - **Depends on**: TK-002
  - **Definition of done**: Unit tests in `tests/unit/test_logger.py` capture
    logs by level and verify env-driven level switching; core modules contain
    no handler configuration.
  - **Notes**: Levels: DEBUG (tensors/iterations), INFO (translation start/end,
    detected language, created files), ERROR/CRITICAL (exceptions).

### Phase 4: Translation engine (REQ-002, REQ-003)

- [x] TK-009 Implement `HuggingFaceProvider` in `infrastructure/providers/hugging_face_provider.py`
  - **Description**: Concretely implement `ITranslatorProvider` using a Hugging
    Face/Transformers pipeline. Lazy loading of model into RAM, forced CPU
    (`device="cpu"`), inference under `torch.no_grad()`, no HTTP calls after
    first download (REQ-002). Map `Language` to tokenizer tags.
  - **Depends on**: TK-006, TK-008
  - **Definition of done**: Unit tests with mocks in
    `tests/integration/test_hugging_face_provider.py` (mock the pipeline) pass;
    `translate_batch` returns results for a list of languages.
- **Notes**: DECIDED model = **facebook/nllb-200-distilled-600M** (multilingual
    NLLB, covers es/en/fr/de/pt/it in a single model — ideal for REQ-003
    multitarget). Language → NLLB tokenizer codes (en→eng_Latn, es→spa_Latn,
    fr→fra_Latn, de→deu_Latn, pt→por_Latn, it→ita_Latn). Torch CPU already
    installed (TK-001 note); `transformers` added here (v5.14.1).
    ENGINE API: Transformers 5.x removed the `translation` pipeline task, so the
    provider drives `AutoModelForSeq2SeqLM` + `AutoTokenizer` directly via
    `generate()` with `set_src_lang_special_tokens`/`convert_tokens_to_ids`
    under `torch.no_grad()` on `device="cpu"`. Engine injected via
    `engine_factory` for mocking. Integration tests (real CPU inference) pass;
    model cached in `~/.cache/huggingface`. Language detection in
    `infrastructure/providers/language_detector.py` (stopword-frequency, TK-010).

- [x] TK-010 Implement auto language detection (REQ-004)
  - **Description**: When source is `Language.AUTO`, detect dominant language of
    the text; propagate resolved language into the result DTO.
  - **Depends on**: TK-004, TK-009
  - **Definition of done**: Unit test in `tests/unit/test_language_detection.py`
    passes (mocks); detection returns a supported `Language`.
  - **Notes**: delegation in `HuggingFaceProvider` or a small dedicated helper in
    infrastructure.

- [x] TK-011 Integration test: real CPU translation pipeline
  - **Description**: Integration test (`tests/integration/test_translation_pipeline.py`)
    runs the real provider on CPU translating a sample text into multiple
    languages and verifying per-language results and failure isolation
    (REQ-003).
  - **Depends on**: TK-009, TK-001
  - **Definition of done**: Test runs with the actual downloaded model on CPU
    and passes; skipping when model unavailable is documented.
  - **Notes**: This may require network once to download the model; CI (TK-024)
    caches HF cache.

### Phase 5 — Markdown processing and persistence (REQ-005, REQ-006, REQ-007)

- [x] TK-012 Implement `MarkdownProcessor` in `infrastructure/processors/markdown_processor.py`
  - **Description**: Implement `IDocumentProcessorContract` using the chosen
    markdown parser. Extract only plain-text nodes and rebuild the AST without
    losing markup; preserve code blocks, tables, images, link URLs exactly,
    translating only visible link labels (REQ-005).
  - **Depends on**: TK-007, TK-001
  - **Definition of done**: Unit tests in `tests/unit/test_markdown_processor.py`
    fail/adapt to: code blocks unchanged, tables preserved, link URLs intact,
    AST reconstruction lossless.
  - **Notes**: IMPLEMENTED with **marko** (NO gfm extension — critical). Root
    cause found: marko's MarkdownRenderer is lossy for GFM tables (drops
    alignment), AND naive string-replacement of translated segments is ambiguous
    when a token (e.g. `docs` or `.`) also appears inside preserved link URLs.
    FIX: parse without gfm so tables are multiline RawText paragraphs; detect &
    skip table paragraphs; MUTATE RawText leaves in place and re-render with
    MarkdownRenderer — byte-for-byte lossless. `extract`/`rebuild` share
    `_iter_text_nodes`; a count mismatch raises ValueError. File persistence:
    `infrastructure/processors/file_io.py`. Service orchestrator:
    `services/translation_service.py` translates nodes individually to guarantee
    1:1 alignment (joining nodes by `\n` is fragile — the model changes line
    count). All I/O wrapped in `DocumentProcessError`.

- [x] TK-013 Implement output file generation (REQ-006, REQ-007)
  - **Description**: Output files named `<filename>_<language>.<ext>` written
    with strict UTF-8, decomposing paths with `pathlib.Path` (REQ-006). Wrap
    read/write errors in `DocumentProcessError` with `ERROR` logs (REQ-007).
  - **Depends on**: TK-005, TK-012
  - **Definition of done**: Integration I/O tests in
    `tests/integration/test_markdown_io.py` verify output naming and UTF-8 on a
    temp filesystem; error cases raise `DocumentProcessError` without corrupting
    memory.
  - **Notes**: Input/output directories and file discovery handled here; see
    examples `/docs/manual.md` → `/docs/manual_es.md`.

- [x] TK-014 Implement `translations_service.py` orchestrator (REQ-001, REQ-003)
  - **Description**: `services/translation_service.py` orchestrates
    dependency-injected translations between the providers (translate_batch)
    and the document processor/output. Guides multi-target flow and error
    isolation of languages (REQ-003) and auto-detection (REQ-004).
  - **Depends on**: TK-009, TK-010, TK-013, TK-012
  - **Definition of done**: Unit tests in `tests/unit/test_translation_service.py`
    mock providers and verify multi-language results and per-language failure
    isolation.
  - **Notes**: The service is the application layer. Keep it free of parser/torch
    imports.

### Phase 6 — CLI entry point

- [x] TK-015 Implement CLI entry point in `main.py`
  - **Description**: Implement `main()` exposed as console script
    `zabavytranslator` → `zabavytranslator:main` (pyproject entry point).
    Accept input file, source language, one or more target languages; wire
    dependencies and run the translation; print results/logs.
  - **Depends on**: TK-014
  - **Definition of done**: `uv run zabavytranslator --help` and a run against a
    sample `.md` succeeds for valid args; invalid args error gracefully.
  - **Notes**: CLI is the presentation/entry layer in the architecture diagram.

### Phase 7 — CI/CD (REQ-010)

- [x] TK-016 Create `.github/workflows/translate_markdown.yml`
  - **Description**: GitHub Actions workflow on `push`/`pull_request` to
    `main`. Installs deps, runs linter, runs `pytest tests/unit/` and
    `pytest tests/integration/`, caches HF models with `actions/cache`
    (`.cache/huggingface`), and triggers translation of Markdown files on push
    (REQ-010).
  - **Depends on**: TK-015, TK-009
  - **Definition of done**: Workflow file exists. Green build achieved locally
    in GitHub; requires merge to `main` to trigger final validation.
  - **Notes**: Runs `flake8`/linter and translation using cached model; uses
    auto-commit for generated translation files.

- [x] TK-017 Verify end-to-end (Definition of Done)
  - **Description**: Confirm all REQ-01…REQ-10 acceptance criteria are met via
    the full unit + integration suite on the CI branch flow, README is up to
    date, coverage ≥80%.
  - **Depends on**: TK-016
  - **Definition of done**: Full `uv run pytest` green, linter green, README
    documents usage, coverage report ≥80%.
  - **Notes**: This is the project-wide DoD gate; merge flow
    `feat/*` → `dev` → `qa` → `main` per AGENTS.md.

- [x] TK-018 (post-mortem) Skip same-language targets + per-execution file logs
  - **Description**: `TranslationService` now skips any target language equal to
    the resolved source (no-op translation), logging the skip. Logging now also
    writes to a per-execution file `zabavytranslator_<AAAAMMDD_HHMMSS>.log`
    under `~/.local/share/zabavytranslator/logs` (overridable with `ZABAVY_LOG_DIR`).
    CI was split into two workflows: `ci.yml` (test + `pip-audit`, on
    dev/qa/main) and `translate.yml` (auto-translation to es/de/fr/pt/it/en, on
    dev→qa only).
  - **Depends on**: TK-017
  - **Definition of done**: Lint green, unit+integration green, coverage ≥80%.
  - **Notes**: Staged on `feat/skip-same-lang-and-file-logs`; not yet merged to `dev`.

- [x] TK-019 (post-mortem) Destination output directory (`-o`/`--output-dir`)
  - **Description**: `TranslationService` and `file_io.output_path_for()` accept an
    optional destination directory. Outputs follow `<name>_<lang>.<ext>` within that
    directory; when omitted they default to the source file's folder. The directory is
    created if it does not exist. CLI exposes it via `-o`/`--output-dir`.
  - **Depends on**: TK-017
  - **Definition of done**: Lint green, unit+integration green, coverage ≥80%, README updated.
  - **Notes**: Staged on `feat/output-dir`; not yet merged to `dev`.