<div align="center">


#  El traductor Zabavy

> **Traductor de Markdown fuera de línea utilizando modelos locales de CPU Hugging Face**➡️

Traducir`.md`Documentos en varios idiomas mientras se conservan bloques de código, tablas, enlaces e imágenes **byte por byte** totalmente privado, sin APIs externas, sin nube.

**Lea este README en su idioma:**
[🇪 Español](docs/README_es.md)· [ Francés](docs/README_fr.md)· [🇪 alemán](docs/README_de.md)· [ Português](docs/README_pt.md)· [ Italiano](docs/README_it.md)

>  Este archivo en inglés es la fuente; las versiones traducidas anteriores son generadas por la propia herramienta (`zabavytranslator README.md -t es ...`¿Por qué no?

* * *

### ️ Tecnologías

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

## ✨ Características

- ¿ Cuál es el problema ?**Traducción para múltiples objetivos** varios idiomas en una sola carrera, con aislamiento de fallas por idioma
- 🔍 **Detección automática del lenguaje fuente**(En el caso de los Estados miembros)`auto`(en inglés)
- ¿ Cuál es el problema ?**Preservación de marcas** Código, tablas, enlaces e imágenes intactos; sólo se traduce texto plano
- ️ **Inferencia de sólo CPU**bajo `torch.no_grad()`, funciona fuera de línea
- ¿ Cuál es el problema ?**Modelo de salida** `<filename>_<language>.md`en UTF-8 estricto
- ️ **Salta objetivos del mismo idioma** se omite automáticamente un objetivo igual a la fuente
- ¿ Cuál es el problema ?**La explotación forestal centralizada**conducido por `LOG_LEVEL`, escrito en un expediente por ejecución
`zabavytranslator_<AAAAMMDD_HHMMSS>.log`bajo `~/.local/share/zabavytranslator/logs`
(se sustituye por `ZABAVY_LOG_DIR`(en inglés)

##  Requisitos

- Python 3.12+
- [UVA](https://docs.astral.sh/uv/)

##  Configuración

```bash
uv sync
```

La primera traducción descarga el modelo NLLB en el caché Hugging Face (`~/.cache/huggingface`); después se ejecuta completamente fuera de línea.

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

**Ejemplo:** `docs/manual.md`¿ Cuál es el problema ?`docs/manual_es.md`y `docs/manual_fr.md`(la misma carpeta).

**Carpeta de salida personalizada:** `zabavytranslator docs/manual.md -t es -o translated`escribe
`translated/manual_es.md`, la creación de la carpeta si es necesario.

**La traducción de este README:**Para mantener los enlaces de idiomas en funcionamiento, ejecute la herramienta en `README.md`con los idiomas objetivo, luego mover los archivos generados en `docs/`, por ejemplo .`zabavytranslator README.md -t es -t fr -t de -t pt -t it -s en && mv README_*.md docs/`Cada uno generado .`README_<lang>.md`en `docs/`a continuación, sustituye el objetivo de enlace correspondiente.

##  Utilizar como una acción de GitHub (traducir otros repositorios)

Puedes reutilizar este proyecto para traducir automáticamente los documentos de Markdown .**en otro repositorio**en cada empuje, usando el flujo de trabajo ya enviado aquí como una plantilla.

### Opción A  copiar el flujo de trabajo en el repo objetivo

Añadir `.github/workflows/translate.yml`en el repositorio que desea traducir (su propia versión de [`translate_markdown.yml`](.github/workflows/translate_markdown.yml)):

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

### Paso a paso

1. **Clonación / publicación**este paquete (o añadirlo como un submodule / trayecto monorepo).
2. **¡Echa un vistazo !**los archivos a traducir (via `actions/checkout`de su repo).
3. **El caché** `~/.cache/huggingface`Así que el modelo se descarga sólo una vez (clave en un ID de modelo fijo).
4. **Huye .** `zabavytranslator <file> -t <langs> -s <src>`por cada uno `.md`Tú lo lograrás.
5. **Compromiso automático**el generado `*_<lang>.md`Los archivos de vuelta al repositorio.

> ️ **Notas**
> - La primera ejecución necesita red para recoger el modelo (~1 GB); después está completamente fuera de línea gracias a la caché.
> - Ajustar .`-t`- ¿ Qué ?`-s`a su conjunto de lenguaje y lenguaje fuente.
> - El flujo de trabajo también realiza pruebas de lint + unidad; deja de lado el `translate`trabajo o mantenerlo dependiendo de si desea que los archivos generados se comprometan.

##  Desarrollo

```bash
uv run ruff check .                  # lint
uv run pytest --cov -q               # unit + integration with coverage
uv run pytest tests/unit -q          # fast unit tests only
uv run pytest tests/integration -q   # real CPU inference (downloads model once)
```

## ️ Arquitectura

```
src/<package>/
  core/            pure domain: Language enum, DTOs, exceptions
  application/     contracts: ITranslatorProvider, IDocumentProcessor
  services/        orchestration: TranslationService
  infrastructure/  logging, providers (HF NLLB), processors (marko, file I/O)
```

##  CI/CD

Acciones de GitHub (`push`- ¿ Qué ?`pull_request`¿ Cómo ?`main`): lint + pruebas, cache del modelo Hugging Face y traducción automática de `docs/`En el empuje.

##  Licencia

[Instituto de Tecnología de la Información](LICENSE) libre y de código abierto.[Código de conducta](CODE_OF_CONDUCT.md)- Sí, también.

* * *

<div align="center">


##  Equipo de desarrollo

| | |
|---|---|
| 👨‍💻 **Juanez** | Lead Developer — architecture, core engine, CI/CD |
| | [@juanezcere](https://github.com/juanezcere) · juanezcere@gmail.com |

>  Construido con ❤️ y IA local, impulsado por la comunidad.

</div>
