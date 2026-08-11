# AGENTS.md

Offline Markdown translator using local CPU Hugging Face models. This repo is a fresh `uv` scaffold — only `src/zabavytranslator/__init__.py` exists. Everything else below is the target design, not yet implemented code.

## Source of truth

- `DESCRIPTION.md` is the authoritative design spec (DDD + SOLID, written in Spanish). It contains the requirements matrix (REQ-01…10), acceptance criteria, and the SOLID architecture.
- `BACKLOG.md` is the work-tracking file. It is the single source of truth for progress: resume work from the **Resume here** section, follow task IDs and dependencies, and update it as tasks are done. Do not re-analyze the whole project when resuming.

## Current state (all 17 BACKLOG tasks done)

Full end-to-end pipeline implemented and tested: `main.py` CLI (argparse) →
`TranslationService` → `HuggingFaceProvider` (NLLB) + `MarkdownProcessor`
(marko, no gfm). See ARCHITECTURE notes in TK-009/TK-012 for hard-won details
(Transformers 5.x API quirks, markdown processor losslessness/link-URL gotcha).

## Layout (planned, per DESCRIPTION.md §7)

- `src/zabavytranslator/` — package root. Import path is `zabavytranslator` (NO underscore).
  - `core/` — pure domain: `types.py` (`Language` enum with ISO codes: auto/es/en/fr/de/pt/it), `models.py` (DTOs), `exceptions.py` (`TranslationError`, `DocumentProcessError`)
  - `application/` — contracts only: `translator_interface.py` (`ITranslatorProvider`), `document_interface.py` (`IDocumentProcessor`)
  - `services/` — orchestration: `translation_service.py`
  - `infrastructure/` — implementations: `logging/logger_config.py`, `providers/hugging_face_provider.py`, `processors/markdown_processor.py`
- `tests/unit/` (mocks) and `tests/integration/` (real CPU inference + filesystem I/O)

## Gotchas

- DESCRIPTION.md §7 tree shows `zabavy_translator/` and `init.py` — aspirational/typos. The real package dir and import are `zabavytranslator`.
- Python is 3.12 (`.python-version`, `pyproject.toml` requires `>=3.12`), not the "3.10+" stated in DESCRIPTION.md.
- Dependency inversion is enforced: layers depend only on `application/` interfaces. Never import `torch`/`transformers`/markdown parser outside `infrastructure/`.
- Tech decisions (recorded in BACKLOG TK-001/TK-002/TK-009): markdown parser = **marko**; linter = **ruff** (line-length 100); model = **facebook/nllb-200-distilled-600M** (multilingual, covers es/en/fr/de/pt/it in one model). `torch` is installed **CPU-only** via the pinned `[[tool.uv.index]]` → `https://download.pytorch.org/whl/cpu`; never reintroduce GPU/`torchvision`/`torchaudio` builds.
- Coverage is enforced via `pytest --cov` with `fail_under = 80`; the 80% target is part of the Definition of Done.
- `transformers` **v5.x removed the `translation` pipeline task**; the provider drives `AutoModelForSeq2SeqLM` + `AutoTokenizer` directly (`set_src_lang_special_tokens`, `convert_tokens_to_ids`, `generate(forced_bos_token_id=...)`). Do not use `pipeline("translation", ...)`. Also `HuggingFaceProvider` lazy-loads via an injectable `engine_factory` for tests.

## Commands (`uv`)

- `uv run python ...` — run inside the project env (no venv committed).
- `uv add <pkg>` / `uv sync` — manage deps; no `requirements.txt` in use.
- Entry point: console script `zabavytranslator` → `zabavytranslator:main`.

## Conventions

- Strict typing, `snake_case`, no `Any` without justification. Apply SOLID + design patterns; TDD — a task is not done without its unit/integration test.
- `LOG_LEVEL` env var drives global log level; modules use `logging.getLogger(__name__)`; `core/` never configures handlers.
- Commit/branch workflow: follow the global conventions — branch names `feat|fix|refactor|docs|chore/{name}`, commits prefixed `(AI)` in Conventional Commits format, merge `feat/*` → `dev` → `qa` → `main`.
