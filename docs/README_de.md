<div align="center">


#  Zabavy Übersetzer

> **Offline Markdown-Übersetzer mit lokalen CPU-Modellen Hugging Face**➡️

Übersetzen `.md`Dokumenten in mehreren Sprachen und gleichzeitig Codeblöcke, Tabellen, Links und Bilder erhalten **Bytes für Bytes** vollständig privat, keine externen APIs, keine Cloud.

**Lesen Sie diesen README in Ihrer Sprache:**
[🇪 Spanisch](docs/README_es.md)· [ Französisch](docs/README_fr.md)· [🇪 Deutsch](docs/README_de.md)· [ Português  Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Português Portugu](docs/README_pt.md)· [ Italiano](docs/README_it.md)

>  Diese englische Datei ist die Quelle; die oben übersetzten Versionen werden vom Werkzeug selbst generiert (`zabavytranslator README.md -t es ...`)).

* * *

### ️ Technologien

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-CPU-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)
![Transformers](https://img.shields.io/badge/🤗%20Transformers-5.x-FFD21E?style=flat-square)
![uv](https://img.shields.io/badge/uv-package%20manager-45B39D?style=flat-square)
![ruff](https://img.shields.io/badge/ruff-linter-D7FF64?style=flat-square&logo=ruff)
![pytest](https://img.shields.io/badge/pytest-tests-0A9EDC?style=flat-square&logo=pytest)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI%2FCD-2088FF?style=flat-square&logo=githubactions)

| Library | Purpose |
|---|---|
| 🤗 `transformers` + PyTorch (CPU) | Local inference — `facebook/nllb-200-distilled-600M` |
| `marko` | Markdown AST parsing (lossless rebuild) |
| `argparse` | CLI entry point |
| `pytest` + `pytest-cov` | Testing & coverage (≥ 80%) |
| `ruff` | Linting |

</div>


* * *

## ✨ Merkmale

-  **Mehrzweckübersetzung** mehrere Sprachen in einem Lauf, mit Ausfallisolation pro Sprache
- 🔍 **Autodetektion der Quellsprache**(`auto`)
-  **Markdown-Erhaltung** Code, Tabellen, Links und Bilder unberührt; nur einfacher Text wird übersetzt
- ️ **Nur CPU-Förderung**unter `torch.no_grad()`, arbeitet offline
-  **Ausgangsmuster** `<filename>_<language>.md`in strenger UTF-8
- ️ **Überspringt Ziele in derselben Sprache** ein Ziel gleich der Quelle wird automatisch weggelassen
-  **Zentraler Holzbau**Geführt von `LOG_LEVEL`, geschrieben an eine Pro-Exekution-Datei
`zabavytranslator_<AAAAMMDD_HHMMSS>.log`unter `~/.local/share/zabavytranslator/logs`
(überschreiten mit `ZABAVY_LOG_DIR`)

##  Anforderungen

- Python 3.12+
- [UV](https://docs.astral.sh/uv/)

##  Einrichtung

```bash
uv sync
```

Die erste Übersetzung lädt das NLLB-Modell in den Cache Hugging Face herunter (`~/.cache/huggingface`); danach läuft sie vollständig offline.

##  Verwendung

```bash
uv run zabavytranslator docs/manual.md -t es -t fr -s en
uv run zabavytranslator docs/manual.md -t de -s auto
uv run zabavytranslator docs/manual.md -t it -s es -o docs -v
```

| Option | Description |
|---|---|
| `-t, --target LANG` | Target ISO code, repeatable (`es`, `en`, `fr`, `de`, `pt`, `it`) |
| `-s, --source LANG` | Source ISO code or `auto` (default) |
| `-o, --output-dir DIR` | Destination directory for translated files (created if missing); defaults to the source file's directory |
| `-v, --verbose` | Enable DEBUG logging |

**Beispiel:** `docs/manual.md`Das ist nicht wahr .`docs/manual_es.md`und `docs/manual_fr.md`(gleiche Ordner).

**Benutzerdefinierte Ausgangsordner:** `zabavytranslator docs/manual.md -t es -o translated`schreibt
`translated/manual_es.md`Wenn nötig, erstellen Sie den Ordner.

**Übersetzen dieses README:**Um die Sprachverbindungen am Arbeitsplatz zu halten, laufen Sie das Werkzeug an `README.md`mit den Zielsprachen, dann die erzeugten Dateien in `docs/`, z.B. `zabavytranslator README.md -t es -t fr -t de -t pt -t it -s en && mv README_*.md docs/`Jeder erzeugt .`README_<lang>.md`in `docs/`dann das entsprechende Linkziel ersetzt.

##  Nutzen als GitHub Action (übersetzen Sie andere Repositories)

Sie können dieses Projekt wiederverwenden , um Markdown-Dokumente automatisch zu übersetzen .**in einem anderen Repositorium**bei jedem Drücken, mit dem Workflow, der bereits hier als Vorlage ausgeliefert wurde.

### Option A  Kopieren Sie den Workflow in das Ziel-Repo

Hinzufügen`.github/workflows/translate.yml`zu dem Repository, das Sie übersetzen möchten (eure eigene Version von [`translate_markdown.yml`](.github/workflows/translate_markdown.yml)):

```yaml
name: Translate Markdown

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  translate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install uv
        uses: astral-sh/setup-uv@v6

      - name: Install dependencies
        run: uv sync --group dev

      - name: Cache Hugging Face models
        uses: actions/cache@v4
        with:
          path: ~/.cache/huggingface
          key: hf-nllb-200-distilled-600M-${{ runner.os }}

      - name: Translate Markdown docs
        run: |
          for f in docs/*.md README.md; do
            uv run zabavytranslator "$f" -t es -t fr -t de -t pt -t it -s auto
          done

      - name: Auto-commit translated files
        uses: stefanzweifel/git-auto-commit-action@v5
        with:
          commit_message: "(AI) chore: auto-translate markdown docs"
          file_pattern: "docs/*_*.md README_*.md"
```

### Schritt für Schritt

1. **Klonen / Veröffentlichen**Dieses Paket (oder fügen Sie es als Untermodul / Monorepo-Pfad hinzu).
2. **Schau mal nach .**die zu übersetzenden Dateien (via `actions/checkout`von Ihrem Repo).
3. **Cache** `~/.cache/huggingface`So wird das Modell nur einmal heruntergeladen (Schlüssel auf einem festen Modell-ID).
4. **Lauf !** `zabavytranslator <file> -t <langs> -s <src>`für jeden `.md`Du schaffst es.
5. **Selbstverpflichtung**die erzeugten `*_<lang>.md`Die Dateien zurück in den Repo.

> ️ **Anmerkungen**
> - Erst benötigt das Netzwerk, um das Modell (~ 1 GB) abzurufen; danach ist es dank des Caches vollständig offline.
> - Passen Sie sich an .`-t`- Was ist los ?`-s`Ihre Sprache und die Quellsprache.
> - Der Workflow liefert auch Lint + Unit-Tests; lassen Sie die `translate`Arbeit oder halten Sie es abhängig davon, ob Sie erzeugte Dateien verpflichten möchten.

##  Entwicklung

```bash
uv run ruff check .                  # lint
uv run pytest --cov -q               # unit + integration with coverage
uv run pytest tests/unit -q          # fast unit tests only
uv run pytest tests/integration -q   # real CPU inference (downloads model once)
```

## ️ Architektur

```
src/<package>/
  core/            pure domain: Language enum, DTOs, exceptions
  application/     contracts: ITranslatorProvider, IDocumentProcessor
  services/        orchestration: TranslationService
  infrastructure/  logging, providers (HF NLLB), processors (marko, file I/O)
```

##  CI/CD

GitHub-Aktionen (`push`- Was ist los ?`pull_request`zu `main`): Lint + Tests, Hugging Face Modell Cache und automatische Übersetzung von `docs/`Auf Druck.

##  Lizenz

[MIT](LICENSE) kostenlos und Open-Source.[Verhaltenskodex](CODE_OF_CONDUCT.md)- Ja, ich auch.

* * *

<div align="center">


##  Entwicklungsteam

| | |
|---|---|
| 👨‍💻 **Juanez** | Lead Developer — architecture, core engine, CI/CD |
| | [@juanezcere](https://github.com/juanezcere) · juanezcere@gmail.com |

>  Gebildet mit ❤️ und lokaler KI, von der Gemeinschaft angetrieben.

</div>
