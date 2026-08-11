# 🏠 Home

Welcome to the **Zabavy Translator** wiki.

**Offline Markdown translator** that uses local, CPU-only Hugging Face models to translate `.md` documents into multiple languages while preserving code blocks, tables, links, and images byte-for-byte. No external APIs, no cloud, full privacy.

## Contents

- [Architecture](Architecture) — how the codebase is organised (DDD + SOLID).
- [Translation Engine](Translation-Engine) — the full pipeline from Markdown to translated output.
- [Contributing](Contributing) — standards, branch/commit workflow, and Definition of Done.
- [Language Support](Language-Support) — supported ISO codes and NLLB tags.
- [Logging & Configuration](Logging-configuration) — environment variables and logging.

## Quick start

```bash
uv sync
uv run zabavytranslator docs/manual.md -t es -t fr -s en
```

## Useful links

- [README](../../README.md) — main project page.
- [Code of Conduct](../../CODE_OF_CONDUCT.md) — community standards.
- [LICENSE](../../LICENSE) — MIT license.