<div align="center">


#  Le traducteur Zabavy

> **Traducteur Markdown hors ligne à l'aide de modèles locaux de CPU Hugging Face**➡️ 

Traduction `.md`documents en plusieurs langues tout en préservant des blocs de code, des tableaux, des liens et des images **en octets par octets** entièrement privé, aucune API externe, aucun nuage.

**Lisez ce README dans votre langue:**
[🇪 Espagnol](docs/README_es.md)· [ Français](docs/README_fr.md)· [🇪 allemand](docs/README_de.md)· [ Português](docs/README_pt.md)· [ Italiano](docs/README_it.md)

>  Ce fichier en anglais est la source; les versions traduites ci-dessus sont générées par l'outil lui-même (`zabavytranslator README.md -t es ...`) sont mises en œuvre.

* * *

### ️ Technologies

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

## ✨ Caractéristiques

-  **Traduction multi-objectifs** plusieurs langues en même temps, avec un isolement de défaillance par langue
-  🔍**Détection automatique du langage source**(de l'année dernière)`auto`Il n' y en a pas d'autre.
-  **Préservation de la marque** code, tableaux, liens et images intacts; seuls les textes simples sont traduits
- ️ **Inference uniquement à base de processeur**sous `torch.no_grad()`, fonctionne hors connexion
-  **Modèle de sortie** `<filename>_<language>.md`en UTF-8 strict
- ️ **Saute des cibles du même langage** une cible égale à la source est omise automatiquement
-  **L'exploitation forestière centralisée**conduit par `LOG_LEVEL`, écrit à un dossier d'exécution
`zabavytranslator_<AAAAMMDD_HHMMSS>.log`sous `~/.local/share/zabavytranslator/logs`
(c' est remplacé par `ZABAVY_LOG_DIR`Il n' y en a pas d'autre.

##  Exigences

- Python 3.12+
- [à l'échelle de l'Union européenne](https://docs.astral.sh/uv/)

##  Installation

```bash
uv sync
```

La première traduction télécharge le modèle NLLB dans le cache Hugging Face (`~/.cache/huggingface`); par la suite, il fonctionne totalement hors connexion.

##  Utilisation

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

**Exemple:** `docs/manual.md`Il s'agit de:`docs/manual_es.md`et `docs/manual_fr.md`(même dossier).

**Dossier de sortie personnalisé:** `zabavytranslator docs/manual.md -t es -o translated`écrit
`translated/manual_es.md`, en créant le dossier si nécessaire.

**La traduction de ce README:**Pour maintenir les liens linguistiques au-dessus de fonctionnement, activez l'outil `README.md`avec les langues cibles, puis déplacer les fichiers générés dans `docs/`, par exemple `zabavytranslator README.md -t es -t fr -t de -t pt -t it -s en && mv README_*.md docs/`- Chacun généré .`README_<lang>.md`dans `docs/`remplace ensuite l'objectif de liaison correspondant.

##  Utilisation en tant qu'action GitHub (traduction d'autres dépôts)

Vous pouvez réutiliser ce projet pour traduire automatiquement les documents de Markdown **dans un autre référentiel**à chaque poussée, en utilisant le flux de travail déjà envoyé ici comme modèle.

### Option A  copier le flux de travail dans le repo cible

Ajouter `.github/workflows/translate.yml`dans le référentiel que vous souhaitez traduire (votre propre version de [`translate_markdown.yml`](.github/workflows/translate_markdown.yml)):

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

### Pas à pas

1. **Cloner / publier**ce paquet (ou l'ajouter sous forme de sous-module / chemin monorepo).
2. **Regardez !**les fichiers à traduire (via `actions/checkout`de votre repo).
3. **Cache** `~/.cache/huggingface`le modèle ne se télécharge qu'une seule fois (clée sur un identifiant de modèle fixe).
4. **On court !** `zabavytranslator <file> -t <langs> -s <src>`pour chaque `.md`Tu peux le faire.
5. **Engagement automatique**le généré `*_<lang>.md`Retournez les fichiers au référentiel.

> ️ **Notes**
> - La première exécution nécessite le réseau pour récupérer le modèle (~ 1 Go); par la suite, il est entièrement hors ligne grâce au cache.
> - Ajustez .`-t`C' est ça ?`-s`à votre ensemble de langages et à votre langue source.
> - Le flux de travail envoie également des tests de lint + unité; déposez le `translate`travail ou de le garder selon que vous voulez des fichiers générés engagés.

##  Développement

```bash
uv run ruff check .                  # lint
uv run pytest --cov -q               # unit + integration with coverage
uv run pytest tests/unit -q          # fast unit tests only
uv run pytest tests/integration -q   # real CPU inference (downloads model once)
```

## ️ Architecture

```
src/<package>/
  core/            pure domain: Language enum, DTOs, exceptions
  application/     contracts: ITranslatorProvider, IDocumentProcessor
  services/        orchestration: TranslationService
  infrastructure/  logging, providers (HF NLLB), processors (marko, file I/O)
```

##  IC/CD

Les actions GitHub (`push`C' est ça ?`pull_request`à `main`): lint + tests, cache du modèle Hugging Face et traduction automatique de `docs/`sur la poussée.

##  Licence

[Le M.I.T.](LICENSE) libre et open-source.[Code de conduite](CODE_OF_CONDUCT.md)Vous aussi.

* * *

<div align="center">


##  Équipe de développement

| | |
|---|---|
| 👨‍💻 **Juanez** | Lead Developer — architecture, core engine, CI/CD |
| | [@juanezcere](https://github.com/juanezcere) · juanezcere@gmail.com |

>  Construit avec ❤️ et l'IA locale, alimenté par la communauté.

</div>
