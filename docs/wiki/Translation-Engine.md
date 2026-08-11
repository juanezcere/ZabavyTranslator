# Translation Engine

The end-to-end pipeline (implemented in `TranslationService`) is:

```
read → extract translatable nodes → detect/confirm source → translate each node
    → rebuild Markdown → write <file>_<lang>.md
```

## Pipeline stages

1. **Read** — `read_document` loads the file as UTF-8.
2. **Extract** — `MarkdownProcessor.extract_translatable` parses the document
   with **marko** and collects only plain-text leaf nodes. Code, tables, links,
   images and fences are left untouched.
3. **Source resolution** — if the source is `auto`, `LanguageDetector` inspects
   the first 500 characters and guesses the language; otherwise the explicit
   source is used (`REQ-004`).
4. **Translate** — every node is translated *individually* so the output node
   count always matches the input (`REQ-005`). Each target language runs in its
   own try/except: a failure in one language never aborts the others (per-language
   failure isolation).
5. **Rebuild** — the processor reconstructs the original Markdown, swapping only
   the translated nodes. Output uses the marko renderer for the non-translated
   parts so everything else is preserved byte-for-byte.
6. **Write** — the result is saved as `<filename>_<lang>.md` in strict UTF-8.

## Translation calls

The provider exposes one contract method:

```python
translate_batch(text, *, source_language, target_languages) -> TranslationResult
```

- Multiple targets are translated in a single call.
- `source_language=Language.AUTO` + empty targets is used for **detection only**.
- The `HuggingFaceProvider` runs inside `torch.no_grad()`, CPU-only, and maps ISO
  codes to NLLB tags internally.

## Failure handling

| Layer | Behaviour |
|---|---|
| Single node | falls back to the original text so the doc still rebuilds |
| Single target language | logged + skipped, other languages continue |
| Read/write | raises `DocumentProcessError` |

## Markdown preservation

The processor never re-serializes the whole tree with marko (its renderer is
lossy, e.g. on tables). Instead, only the plain-text nodes are swapped; the
original bytes around them are preserved.

## Interfaces (application/)

- `ITranslatorProvider.translate_batch(...)`
- `IDocumentProcessor.extract_translatable(content) -> list[str]`
- `IDocumentProcessor.rebuild(content, translated_nodes, source, target) -> str`