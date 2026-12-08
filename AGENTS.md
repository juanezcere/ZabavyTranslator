# AGENTS.md

Local text translator built with Python + `uv`. The codebase provides CLI, FastAPI, and PySide6 GUI entry points over a shared translation flow.

## Current state (actual)

- Package: `zabavytranslator` (`src/zabavytranslator/`).
- Entry point: `zabavytranslator = zabavytranslator:main` (`src/zabavytranslator/main.py`).
- CLI (`src/zabavytranslator/presentation/cli.py`): parses args, runs text translation, or starts API/GUI.
- API (`src/zabavytranslator/presentation/api.py`): FastAPI app with `GET /health` and `POST /translate`.
- GUI (`src/zabavytranslator/presentation/gui.py`): PySide6 window; runs translation in a `QThread`.
- Translation flow (`src/zabavytranslator/infrastructure/shared.py`): builds one MarianMT model per target (`Helsinki-NLP/opus-mt-{source}-{target}`) via `transformers`/PyTorch and executes translator commands.
- Domain: `src/zabavytranslator/core/` (`enums.py`, `models.py`, `ports.py`).
- Logging: `src/zabavytranslator/logger.py` (console + timestamped file; default dir `~/.local/share/zabavytranslator/logs`).
- Tests: `tests/unit/` only (mocked). No `tests/integration/` directory currently.

## Important reality checks

- `README.md` must reflect the real implementation. Do not describe NLLB/marko/Markdown translation/services layers unless they exist in code.
- Python version is `3.14` (`.python-version`, `pyproject.toml` `requires-python >=3.14`).
- `-f/--file` exists in CLI args but is not implemented yet.
- `core/` is pure domain; do not configure handlers there.
- Translation/provider code currently lives in `infrastructure/` (not a separate `services/` or `application/` layer in this tree).

## Commands

- `uv sync` (deps)
- `uv sync --extra api` / `uv sync --extra gui`
- `uv run zabavytranslator -t "Hello" -s en -l es,fr`
- `uv run zabavytranslator --api` / `uv run zabavytranslator --gui`
- `uv run pytest -q`
- `uv run ruff check .`

## Conventions

- Use `uv` for deps/running; no committed venv.
- Strict typing, `snake_case`, no `Any` without justification.
- Use `logging.getLogger(__name__)` in modules; central config in `logger.py`.
- Do not commit `.env*` or local runtime/log/data artifacts.
- Branch/commit workflow: `feat|fix|refactor|docs|chore/*`; Conventional Commits prefixed `(AI)`.
