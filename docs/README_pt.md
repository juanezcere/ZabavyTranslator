<div align="center">


#  Zabavy Traductor

> **Traductor Offline Markdown usando modelos locais de CPU Hugging Face**➡️

Traduzir `.md`documentos em várias línguas, preservando blocos de código, tabelas, links e imagens **Bytes por byte** totalmente privada, sem APIs externas, sem nuvem.

**Leia este README em sua língua:**
[🇪 Espanhol](docs/README_es.md)· [ Francês](docs/README_fr.md)· [🇪 Alemão](docs/README_de.md)· [ Português](docs/README_pt.md)· [ Italiano](docs/README_it.md)

>  Este arquivo em inglês é a fonte; as versões traduzidas acima são geradas pela própria ferramenta (`zabavytranslator README.md -t es ...`)).

* * *

### ️ Tecnologias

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

-  **Tradução multi-alvo** várias línguas numa única corrida, com isolamento de falhas por língua
- 🔍 **Detecção automática da linguagem-fonte**(Proposta de alteração)`auto`)
-  **Preservação de marcas** código, tabelas, links e imagens intactos; apenas texto simples é traduzido
- ️ **Inferência apenas para CPU**sub `torch.no_grad()`, funciona offline
-  **Padrão de saída** `<filename>_<language>.md`em UTF-8 estritamente
- ️ **Salta alvos da mesma língua** um alvo igual à fonte é omitido automaticamente
-  **Fornecimento de madeira centralizado**conduzido por `LOG_LEVEL`, escrito num ficheiro por execução
`zabavytranslator_<AAAAMMDD_HHMMSS>.log`sub `~/.local/share/zabavytranslator/logs`
(substituir com `ZABAVY_LOG_DIR`)

##  Requisitos

- Python 3.12+
- [UVA](https://docs.astral.sh/uv/)

##  Configuração

```bash
uv sync
```

A primeira tradução descarrega o modelo NLLB no cache Hugging Face (`~/.cache/huggingface`); em seguida, é totalmente desconectado.

##  Utilização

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

**Exemplo:** `docs/manual.md`→ `docs/manual_es.md`E ...`docs/manual_fr.md`(a mesma pasta).

**Cartão de saída personalizado:** `zabavytranslator docs/manual.md -t es -o translated`escreve
`translated/manual_es.md`, criando a pasta se necessário.

**Traduzindo este README:**Para manter os links de linguagem em funcionamento, siga a ferramenta ligada `README.md`com as línguas-alvo, em seguida, mover os arquivos gerados para `docs/`, por exemplo .`zabavytranslator README.md -t es -t fr -t de -t pt -t it -s en && mv README_*.md docs/`Cada um gerado .`README_<lang>.md`em `docs/`Em seguida, substitui o alvo de ligação correspondente.

##  Utilize como uma ação do GitHub (traduza outros repositórios)

Você pode reutilizar este projeto para traduzir automaticamente documentos de Markdown **em outro repositório**a cada empurrão, usando o fluxo de trabalho já enviado aqui como um modelo.

### Opção A  copiar o fluxo de trabalho no repo alvo

Adicionar`.github/workflows/translate.yml`para o repositório que deseja traduzir (a sua própria versão de [`translate_markdown.yml`](.github/workflows/translate_markdown.yml)):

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

### Passo a passo

1. **Clone / publicar**Este pacote (ou adicioná-lo como um submódulo / caminho monorepo).
2. **Veja lá.**Os ficheiros a traduzir (via `actions/checkout`do seu repo).
3. **Cache** `~/.cache/huggingface`Assim, o modelo é baixado apenas uma vez (chave em um ID fixo do modelo).
4. **Corra!** `zabavytranslator <file> -t <langs> -s <src>`Para cada um .`.md`Tu consegues.
5. **Compromissos automáticos**o gerado `*_<lang>.md`Arquivos de volta ao repo.

> ️ **Notas**
> - A primeira execução precisa de rede para buscar o modelo (~ 1 GB); depois ele está totalmente offline graças ao cache.
> - Ajustar .`-t`- Não .`-s`para o seu conjunto de linguagem e linguagem fonte.
> - O fluxo de trabalho também envia testes de linte + unidade; solte o `translate`trabalho ou mantê-lo dependendo se você quer arquivos gerados comprometidos.

##  Desenvolvimento

```bash
uv run ruff check .                  # lint
uv run pytest --cov -q               # unit + integration with coverage
uv run pytest tests/unit -q          # fast unit tests only
uv run pytest tests/integration -q   # real CPU inference (downloads model once)
```

## ️ Arquitetura

```
src/<package>/
  core/            pure domain: Language enum, DTOs, exceptions
  application/     contracts: ITranslatorProvider, IDocumentProcessor
  services/        orchestration: TranslationService
  infrastructure/  logging, providers (HF NLLB), processors (marko, file I/O)
```

##  CI/CD

Ações do GitHub (`push`- Não .`pull_request`para `main`): lint + testes, cache do modelo Hugging Face e tradução automática de `docs/`A empurrar.

##  Licença

[MIT](LICENSE) livre e de código aberto.[Código de Conduta](CODE_OF_CONDUCT.md)- Eu também.

* * *

<div align="center">


##  Equipa de Desenvolvimento

| | |
|---|---|
| 👨‍💻 **Juanez** | Lead Developer — architecture, core engine, CI/CD |
| | [@juanezcere](https://github.com/juanezcere) · juanezcere@gmail.com |

>  Construído com ❤️ e IA local, alimentado pela comunidade.

</div>
