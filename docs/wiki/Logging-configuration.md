# Logging & Configuration

## Logging

Logging is centralized in `zabavytranslator/infrastructure/logging/logger_config.py`
and configured once through `configure_logging()`.

- Format: `[%(asctime)s][%(levelname)s][%(name)s] %(message)s`
- Date format: `%Y-%m-%dT%H:%M:%S%z` (ISO 8601 with timezone)
- Handlers: `logging.StreamHandler` (stderr) **and** a `logging.FileHandler` writing to a
  per-execution file `zabavytranslator_<AAAAMMDD_HHMMSS>.log`
- Every module uses `logging.getLogger(__name__)`.
- The **core/domain layer never configures handlers**.

### Log files

Logs are persisted to a per-execution file named `zabavytranslator_<FECHA>.log`
(``AAAAMMDD_HHMMSS``, e.g. `zabavytranslator_20260807_143025.log`), so every
run gets its own file. Files are written to:

- Default: `~/.local/share/zabavytranslator/logs` (XDG data home)
- Override with the `ZABAVY_LOG_DIR` environment variable

### Controlling the level

The global level is driven by the `LOG_LEVEL` environment variable:

```bash
LOG_LEVEL=DEBUG uv run zabavytranslator docs/manual.md -t es
```

Valid values: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.
Defaults to `INFO` when unset or invalid (an invalid value logs a warning and
falls back to `INFO`).

The CLI also exposes `-v/--verbose` which enables `DEBUG` logging.

## Environment variables

| Variable | Purpose | Default |
|---|---|---|
| `LOG_LEVEL` | Global logging level | `INFO` |
| `ZABAVY_LOG_DIR` | Directory for per-execution log files | `~/.local/share/zabavytranslator/logs` |
| `HF_HOME` / `HF_HUB_CACHE` | Hugging Face model cache location | `~/.cache/huggingface` |

Environment variables live in `.env*` files which are **never committed**.

## Configuration environments

The project defines three environments: `dev`, `qa`, and `main`. Model downloads
happen once into the HF cache; after that the tool runs fully offline.