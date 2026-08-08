<div align="center">


#  Traslatore Zabavy

> **Traduttore Offline Markdown utilizzando i modelli locali di CPU Hugging Face**➡️

Traduci `.md`Documenti in più lingue pur conservando blocchi di codice, tabelle, collegamenti e immagini **Bytes-per-byte** completamente privata, nessuna API esterna, nessun cloud.

**Leggi questo README nella tua lingua:**
[🇪 Español](docs/README_es.md)· [ Francese](docs/README_fr.md)· [🇪 tedesco](docs/README_de.md)· [ Português](docs/README_pt.md)· [ Italiano](docs/README_it.md)

>  Questo file inglese è la fonte; le versioni tradotte sopra sono generate dallo strumento stesso (`zabavytranslator README.md -t es ...`)).

* * *

### ️ Tecnologie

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

## ✨ Caratteristiche

-  **Traduzione multi-obiettivo** diverse lingue in una sola corsa, con isolamento del fallimento per lingua
- 🔍 **Rilevazione automatica del linguaggio sorgente**(cfr.`auto`)
-  **Conservazione del marchio** codice, tabelle, collegamenti e immagini intatti; è tradotto solo testo semplice
- ️ **Inferenza solo per CPU**sotto`torch.no_grad()`, funziona offline
-  **Modello di uscita** `<filename>_<language>.md`in stretta UTF-8
- ️ **Salta gli obiettivi della stessa lingua** un obiettivo pari alla fonte viene omesso automaticamente
-  **Taglio centralizzato**guidato da `LOG_LEVEL`, iscritto a un fascicolo per esecuzione
`zabavytranslator_<AAAAMMDD_HHMMSS>.log`sotto`~/.local/share/zabavytranslator/logs`
(correre con `ZABAVY_LOG_DIR`)

##  Requisiti

- Python 3.12+
- [UVA](https://docs.astral.sh/uv/)

##  Impostazione

```bash
uv sync
```

La prima traduzione scarica il modello NLLB nella cache Hugging Face (`~/.cache/huggingface`); successivamente si esegue completamente offline.

##  Uso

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

**Esempio:** `docs/manual.md`→ `docs/manual_es.md`e ...`docs/manual_fr.md`(la stessa cartella).

**Carpeta di uscita personalizzata:** `zabavytranslator docs/manual.md -t es -o translated`Scrive
`translated/manual_es.md`, creando la cartella se necessario.

**Traduzione di questo README:**Per mantenere funzionanti i collegamenti linguistici, eseguire lo strumento su `README.md`con le lingue di destinazione, quindi spostare i file generati in `docs/`, ad esempio .`zabavytranslator README.md -t es -t fr -t de -t pt -t it -s en && mv README_*.md docs/`- Ciascuno generato .`README_<lang>.md`in .`docs/`sostituisce quindi l'obiettivo di collegamento corrispondente.

##  Utilizzare come azione GitHub (tradurre altri repository)

Puoi riutilizzare questo progetto per tradurre automaticamente i documenti di Markdown .**in un altro deposito**con ogni spinta, utilizzando il flusso di lavoro già inviato qui come modello.

### Opzione A  copiare il flusso di lavoro nel repo di destinazione

Aggiungi`.github/workflows/translate.yml`al repository che si desidera tradurre (la propria versione di [`translate_markdown.yml`](.github/workflows/translate_markdown.yml)):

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

### Passo dopo passo

1. **Clonazione / pubblicazione**Questo pacchetto (o aggiungerlo come sottomodulo / percorso monorepo).
2. **Guarda qui.**i file da tradurre (via `actions/checkout`della tua riserva).
3. **Cache** `~/.cache/huggingface`quindi il modello viene scaricato solo una volta (chiave su un ID modello fisso).
4. **Corri .** `zabavytranslator <file> -t <langs> -s <src>`per ogni `.md`Tu ce la fai.
5. **Impegno automatico**il generato `*_<lang>.md`I file sono tornati al repo.

> ️ **Notte**
> - La prima esecuzione richiede la rete per recuperare il modello (~1 GB); successivamente è completamente offline grazie alla cache.
> - Aggiusta .`-t`- Cosa ?`-s`all'insieme linguistico e alla lingua sorgente.
> - Il flusso di lavoro trasmette anche test di lint + unit;`translate`lavoro o mantenerlo a seconda se si desidera i file generati impegnati.

##  Sviluppo

```bash
uv run ruff check .                  # lint
uv run pytest --cov -q               # unit + integration with coverage
uv run pytest tests/unit -q          # fast unit tests only
uv run pytest tests/integration -q   # real CPU inference (downloads model once)
```

## ️ Architettura

```
src/<package>/
  core/            pure domain: Language enum, DTOs, exceptions
  application/     contracts: ITranslatorProvider, IDocumentProcessor
  services/        orchestration: TranslationService
  infrastructure/  logging, providers (HF NLLB), processors (marko, file I/O)
```

##  CI/CD

Azioni di GitHub (`push`- Cosa ?`pull_request`a .`main`): lint + test, cache del modello Hugging Face e traduzione automatica di `docs/`Su spinta.

##  Licenza

[MIT](LICENSE) gratuito e open-source.[Codice di condotta](CODE_OF_CONDUCT.md)- Anche tu.

* * *

<div align="center">


##  Team di sviluppo

| | |
|---|---|
| 👨‍💻 **Juanez** | Lead Developer — architecture, core engine, CI/CD |
| | [@juanezcere](https://github.com/juanezcere) · juanezcere@gmail.com |

>  Costruito con ❤️ e AI locale, alimentato dalla comunità.

</div>
