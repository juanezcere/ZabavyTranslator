# Language Support

All languages map to **ISO 639-1** codes and are defined in
`zabavytranslator/core/types.py` (`Language` enum).

| Enum member | ISO code | Name | NLLB tag |
|---|---|---|---|
| `AUTO` | `auto` | Automatic detection (sentinel) | — |
| `SPANISH` | `es` | Spanish | `spa_Latn` |
| `ENGLISH` | `en` | English | `eng_Latn` |
| `FRENCH` | `fr` | French | `fra_Latn` |
| `GERMAN` | `de` | German | `deu_Latn` |
| `PORTUGUESE` | `pt` | Portuguese | `por_Latn` |
| `ITALIAN` | `it` | Italian | `ita_Latn` |

All languages are served by a single model checkpoint,
`facebook/nllb-200-distilled-600M`.

## Rules

- `AUTO` is allowed only as a **source** language; it is rejected as a target.
- Unknown codes raise `ValueError` ("Unsupported language code").
- Targets are repeatable on the CLI: `-t es -t fr -t de`.
- Output files follow the pattern `<basename>_<iso>.md`.

## Detection (REQ-004)

When `-s auto` is used, the `LanguageDetector` inspects the text (first 500
characters) and returns the most likely `Language`. The whole document is then
translated using that resolved language as source.