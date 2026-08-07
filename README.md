# Zabavy Translator

Offline Markdown translator using local CPU Hugging Face models. Translates
`.md` documents into multiple languages while preserving code blocks, tables,
links and images byte-for-byte, without sending data to external APIs.

Built with DDD + SOLID (dependency inversion: the application layer depends only
on interfaces in `src/zabavytranslator/application/`).

## Features

- Multi-target translation in a single run (REQ-03) with per-language failure
  isolation.
- Auto source-language detection (REQ-04).
- Markdown syntax preservation via AST: code, tables, links and images are kept
  intact; only plain text is translated (REQ-05).
- Local CPU inference with `facebook/nllb-200-distilled-600M` under
  `torch.no_grad()`; no network calls after the first model download (REQ-02).
- Output files named `<filename>_<language>.md` written in strict UTF-8
  (REQ-06).
- Configurable logging via the `LOG_LEVEL` environment variable (REQ-08,
  REQ-09).

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
uv sync
```

The first translation downloads the NLLB model into the Hugging Face cache
(`~/.cache/huggingface`); afterwards it runs fully offline.

## Usage

```bash
uv run zabavytranslator docs/manual.md -t es -t fr -s en
uv run zabavytranslator docs/manual.md -t de -s auto
```

Options:

- `-t LANG` (repeatable): target ISO code(s) — `es`, `en`, `fr`, `de`, `pt`,
  `it`.
- `-s LANG`: source ISO code or `auto` (default) to detect automatically.
- `-v`: verbose DEBUG logging.

Example: `docs/manual.md` translated to `es` and `fr` produces
`docs/manual_es.md` and `docs/manual_fr.md`.

## Development

```bash
uv run ruff check .              # lint
uv run pytest --cov -q           # unit + integration tests with coverage
uv run pytest tests/unit -q      # fast unit tests only
uv run pytest tests/integration -q  # real CPU inference (downloads model)
```

Integration tests require network access on the first run to download the model
and are skipped automatically when it is unavailable.

## CI/CD

`.github/workflows/translate_markdown.yml` runs lint + unit/integration tests on
`push`/`pull_request` to `main`, caches the Hugging Face model, and auto-
translates Markdown files in `docs/` on pushes to `main`.

## Architecture

```
src/zabavytranslator/
  core/            pure domain: Language enum, DTOs, exceptions
  application/     contracts: ITranslatorProvider, IDocumentProcessor
  services/        orchestration: TranslationService
  infrastructure/  logging, providers (HF NLLB), processors (marko, file I/O)
```

## License

Proprietary.
