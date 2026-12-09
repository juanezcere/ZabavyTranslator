<div align="center">

# Zabavy Translator

Offline text translator using local Hugging Face MarianMT models (CPU or CUDA).

</div>

## What it does

- Translates plain text or supported files from one source language to one or more target languages.
- Runs locally with `transformers` + PyTorch (`Helsinki-NLP/opus-mt-{source}-{target}` models).
- Exposes three entry modes: CLI, FastAPI API, and a PySide6 desktop GUI.
- Writes execution logs to a local log file.

### File translation

- Supported formats: `.txt`, `.md`, `.json`.
- Output files are written to `-o/--output` as `name.<lang>.ext`.
- Translation is done by chunks (paragraph/block based) and models are loaded once per target language.
- Default behavior preserves JSON keys and Markdown code fences/inline code; `--override` translates them too.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
uv sync
```

Optional extras:

```bash
uv sync --extra api
uv sync --extra gui
```

The first translation for a language pair downloads the corresponding Hugging Face model. After that, cached models can be used offline.

## CLI usage

```bash
uv run zabavytranslator -t "Hello world" -s en -l es,fr
uv run zabavytranslator -t "Bonjour" -s fr -l en -d cpu
uv run zabavytranslator -f ./note.md -s en -l es,fr -o ./out
uv run zabavytranslator -f ./data.json -s en -l es -o ./out --override
uv run zabavytranslator --api --host 127.0.0.1 --port 8000
uv run zabavytranslator --gui
```

| Option | Description |
|---|---|
| `-t, --text TEXT` | Input text to translate |
| `-f, --file FILE` | Input file to translate (`.txt`, `.md`, `.json`) |
| `-o, --output DIR` | Output directory for translated files (`name.<lang>.ext`) |
| `--override` | Also translate JSON keys and Markdown code blocks/inline code |
| `-s, --source LANG` | Source language code (default: `en`) |
| `-l, --targets LANGS` | Comma-separated target language codes (example: `es,fr,de`) |
| `-d, --device DEVICE` | Device override (`cpu` or `cuda`) |
| `--api` | Start the FastAPI server |
| `--gui` | Start the desktop GUI |
| `--host HOST` | API host (default: `127.0.0.1`) |
| `--port PORT` | API port (default: `8000`) |
| `-v, --verbose` | Increase log verbosity |
| `--version` | Show version |

Supported language codes are defined in `src/zabavytranslator/core/enums.py` (`LanguageType`).

## API

Start the server:

```bash
uv run zabavytranslator --api
```

Endpoints:

- `GET /health` → `{"status":"ok"}`
- `POST /translate`

Request body:

```json
{
  "source_text": "Hello world",
  "source_language": "en",
  "target_languages": ["es", "fr"],
  "device_name": "cpu"
}
```

## GUI

```bash
uv sync --extra gui
uv run zabavytranslator --gui
```

The GUI allows selecting source language, target languages, device, and input text, then shows translation results.

## Logging

- Logger configuration lives in `src/zabavytranslator/logger.py`.
- Default log directory: `~/.local/share/zabavytranslator/logs`.
- Each configured logger writes to console (`stderr`) and to a timestamped `.log` file.
- Default level is `INFO`; `-v` changes CLI logger level at runtime.

## Development

```bash
uv run pytest -q
uv run ruff check .
```

Project config: `pyproject.toml` (pytest/ruff/coverage settings). Coverage target is configured as `fail_under = 80`.

## Project structure

```text
src/zabavytranslator/
  core/            enums, models, ports
  infrastructure/  translation factory/execution and text translator command
  presentation/    cli, api, gui
  env.py           environment variable loading
  logger.py        logging setup
  main.py          application entry point
tests/
  unit/            unit tests (mocked; no model download)
```

## Notes

- `-f/--file` requires `-o/--output`.
- Translation quality/availability depends on the selected MarianMT model pair (`Helsinki-NLP/opus-mt-{source}-{target}`).
- JSON output is re-serialized (format/indentation may change) but data is preserved.
- Do not commit `.env` files or local runtime data.
