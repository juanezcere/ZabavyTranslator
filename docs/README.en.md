<div align="center">

# Zabavy Translator

Text translator using local MarianMT Hugging Face models (in CPU or CUDA).

### * * By Juanez * *

![tests](https://github.com/pynezone-io/pynezone/actions/workflows/integration.yml/badge.svg)
![versions](https://img.shields.io/pypi/pyversions/reflex.svg)
[![Documentation](https://img.shields.io/badge/Documentation%20-Introduction%20-%20%23007ec6)] (https://reflex.dev/docs/getting-started/introduction)

</div>

---

<div align="center">

[English] (https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.es.md)
[English] (https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.en.md)
[Deutsch](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.de.md)
[Italiano] (https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.it.md)
[Français] (https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.fr.md)
[Português] (https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.pt.md)
(https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.cn.md)
[日本語](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.jp.md)
(https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.kr.md)

</div>

---

## Description

This project seeks to have a fast, local and offline translation service from the internet.

Allows translation of text and formatted files `.txt`, `.md`, `.json`. Output files are written in `-o/--output` as `name.<lang>.ext`.

Run locally with models of `transformers` + PyTorch (`Helsinki-NLP/opus-mt-{source}-{target}`).

Can be used by means of four interfaces:

- **GUI**: Graphical user interface in window.
- **CLI**: Terminal interface for the user.
- **API**: Application Communication Interface.
- **WEB**: Web interface served by the API.

> **Note:** The quality and availability of the translation depends on the model pair selected for MarianMT (`Helsinki-NLP/opus-mt-{source}-{target}`).

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## • Permits

The folder `scripts` contains pieces of code that perform different actions:

- `run.sh`: Run the software.
- `test.sh`: Runs the software validations.
- `install.sh`: Installs the dependencies of the project.
- `deploy.sh`: Spreads the changes to the described branch.

> **Note:** It is necessary to give execution permissions to the files to run them `chmod -x <file>`.

## Installation

To install you can run the script `install.sh`.

Available environments:

- base: Install the base libraries of the project.
- api: Install the required libraries for the API.
- gui: Install the necessary libraries for the GUI.
- dev: Install all the libraries of the project.

```sh
chmod -x ./scripts/install.sh
./scripts/install.sh <"branch"> <"environment">
```

> **Note:** The parameters are optional and can be left empty, this will install the version of the current branch of `git` with the environment `dev`.

It can also be installed manually

```sh
# Base
uv sync --no-dev
# API
uv sync --extra api --no-dev
# GUI
uv sync --extra gui --no-dev
# DEV
uv sync --extra api --extra gui --group dev
```

## Test

The tests are integrated into the project and can be executed by means of the script `test.sh`.

```sh
chmod -x ./scripts/test.sh
./scripts/test.sh <"branch">
```

> **Note:** The parameters are optional and can be left empty, this will perform tests in the version of the current branch of `git`.

Tests and validations can also be performed manually

```sh
uv run --with pip-audit pip-audit --local
uv run ruff format .
uv run ruff check . --fix
uv run mypy src
uv run pytest tests --cov -q
```

## Implementation

Running the software can be carried out by four ways, and can be parameterized at the time of running.


| Option  Description
|---|---|
| `-t, --text TEXT` Text to translate
| `-f, --file FILE` File to translate (`.txt`, `.md`, `.json`) |
| `-o, --output DIR` Output directory for translated files (`name.<lang>.ext`) |
| `--override` Keys are also translated into JSON files and code blocks in Markdown
| `-s, --source LANG` Input language code (default: `en`) |
| `-l, --targets LANGS` Output language codes separated by commas (Example: `es,fr,de`) |
| `-d, --device DEVICE` Device to run (`cpu` or `cuda`) |
| `--api` Starts API server
| `--gui` Start the GUI window
| `--host HOST` Change the API host (default: `127.0.0.1`) |
| `--port PORT` Change the API port (default: `8000`) |
| `-v, --verbose` Increases the level of logging
| `--version` Shows software version

> **Note:** Ensure permission allocation of the file `run.sh` with `chmod -x ./scripts/run.sh` to run the project from this point. Otherwise replace the command with `uv run zabavytranslator`.


### CLI

Integrated CLI that performs the translation from the command line.

```sh
./scripts/run.sh -t "Hello world" -s en -l es,fr
./scripts/run.sh -t "Bonjour" -s fr -l en -d cpu
./scripts/run.sh -f ./note.md -s en -l es,fr -o ./out
./scripts/run.sh -f ./data.json -s en -l es -o ./out --override
```

> **Note:** parameter `-f/--file` requires `-o/--output`.

### GUI

Install a window with the graphical user interface.

```sh
./scripts/install.sh dev gui
./scripts/run.sh --gui
```

### API

Instance the API server.

```sh
./scripts/run.sh --api --host 127.0.0.1 --port 8000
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

### WEB

A basic web page with a translation interface will be displayed at the instance of the API [http://localhost:8000/] (http://localhost:8000/).


## Project structure

```text
📁 src/
└── 📁 zabavytranslator/
    ├── 📁 core/            # enums, models, ports
    |   ├── 📄 enums.py
    |   ├── 📄 models.py
    |   └── 📄 ports.py
    ├── 📁 infrastructure/  # translation factory/execution and text translator command
    ├── 📁 presentation/    # cli, api, gui
    |   ├── 📄 api.py
    |   ├── 📄 cli.py
    |   ├── 📄 gui.py
    |   └── 📄 index.html   # Web page served by the API.
    ├── 📄 env.py           # environment variable loading
    ├── 📄 logger.py        # logging setup
    └── 📄 main.py          # application entry point
📁 tests/
├── 📁 unit/                # unit tests
└── 📁 integration/         # integration tests
📁 scripts/
├── 📄 run.sh
├── 📄 install.sh
├── 📄 test.sh
└── 📄 deploy.sh
```

## About the developer

<div align="center">

# Juan Esteban García Cardona.

### Software Engineering Specialist & Electronic Engineer

<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/profile/light.jpg?raw=true#gh-light-model-only" alt="Developer photo with dark background" width="200">
<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/profile/dark.jpg?raw=true#gh-dark-model-only" alt="Developer photo with light background" width="200">

</div>

---

Electronic engineer with extensive experience in hardware and software development and design, with a special focus on embedded systems and algorithms.

My versatility is based on mastery of various programming languages such as Python, C, C++ and Javascript, as well as script creation and API development.
In addition, I have a solid experience in frontend development, using HTML, CSS and JavaScript, and working with frameworks such as Vue.js and React.

My passion for programming is reflected in my ability to develop comprehensive software solutions, including small video games, and my ability to work with web technologies, such as API REST and SOAP. Passionate for innovation and research, which allows me to stay up to date on the latest technological trends. My learning and teamwork skills allow me to easily adapt to new environments and collaborate efficiently in complex projects.



Visit my [portafolio](https://juanezcere.github.io/) to learn more about my projects.


I am currently working with [PiMedica S.A.] (https://pimedica.com/).

With my knowledge I have developed in companies like

<div align="center">

[<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/companies/pimedica.png?raw=true" alt="PiMedica Logo" width="70px">](https://pimedica.com/) &nbsp;  &nbsp; [<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/companys/k2k.png?raw=true"K2K Logo Solutions" width="70px"](https://k2ksolutions.com/) &nbsp;  &nbsp; [<img src="https://ginthub.com/juanezcerex"]

</div>

### Contact

<div align="center">

[Phone number](https://wa.me/12345667890) &nbsp;  &nbsp;  [E-mail](mail:juanezcere@gmail.com)

</div>

### Social networks

<div align="center">

[Page](https://juanezcere.github.io/) &nbsp;  &nbsp;  [GitHub](https://github.com/juanezcere) &nbsp;  &nbsp;  [LinkedIn](https://www.linkedin.com/in/juan-esteban-garcia-cardona-22122238/) &nbsp;  &nbsp;  [Youtube](https://www.youtube.com/@MrJuanezzz)

</div>

## Licence

**Zabavy** is open source and licensed under [MIT] (LICENSE).
