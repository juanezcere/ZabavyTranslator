<div align="center">

# Zabavy Translator

Textübersetzer mit lokalen MarianMT Hugging Face-Modellen (in CPU oder CUDA).

### ** ** By Juanez ï**

![tests](https://github.com/pynecone-io/pynecone/actions/workflows/integration.yml/badge.svg)
![versions](https://img.shields.io/pypi/pyversions/reflex.svg)
[![Documentation](https://img.shields.io/badge/Documentation%20-Introduction%20-%20%23007ec6)](https://reflex.dev/docs/getting-started/introduction)

</div>

---

<div align="center">

[Deutsch](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.de.md) în
[English](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.en.md) în
[Deutsch](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.de.md) în
[Italiano](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.it.md) în
[Français](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.fr.md) în
[Português](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.pt.md) în
Die Kommission stellt fest, dass die in Artikel 1 Absatz 1 Buchstabe a genannten Maßnahmen nicht mit dem Binnenmarkt vereinbar sind, da sie den Wettbewerb verfälschen oder zu verfälschen drohen.
ота [日本語](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.jp.md) ота
Die Kommission stellt fest, dass die in Artikel 1 Absatz 1 Buchstabe a genannten Maßnahmen nicht mit dem Binnenmarkt vereinbar sind, da sie den Wettbewerb verfälschen oder zu verfälschen drohen.

</div>

---

## Beschreibung

Dieses Projekt will einen schnellen, lokalen und Offline-Übersetzungsdienst vom Internet haben.

Ermöglicht formatierte Text- und Dateiübersetzung `.txt`, `.md`, `.json`. Die Ausgabedateien sind in `-o/--output` wie `name.<lang>.ext`.

Es läuft lokal mit Modellen von `transformers` +PyTorch (`Helsinki-NLP/opus-mt-{source}-{target}`).

Es kann über vier Schnittstellen verwendet werden:

- **GUI**: Grafische Benutzeroberfläche im Fenster.
- **CLI**: Terminal-Schnittstelle für den Benutzer.
- **API**: Anwendungskommunikationsschnittstelle.
- **WEB**: Web-Schnittstelle, die von der API bedient wird.

> **Anmerkung:** Die Qualität und Verfügbarkeit der Übersetzung hängt vom gewählten Modellpaar für MarianMT ab (`Helsinki-NLP/opus-mt-{source}-{target}`).

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## Genehmigungen

Der Ordner HELIOS `scripts` enthält einige Code-Teile, die verschiedene Aktionen durchführen:

- `run.sh`: Führen Sie die Software aus.
- `test.sh`: Führen Sie die Validierungen der Software aus.
- `install.sh`: Installs the dispenscies of the project.
- `deploy.sh`: Zeigt die Änderungen auf den beschriebenen Zweig an.

> **Anmerkung:** Die Dateien müssen ausgeführt werden, um sie auszuführen. `chmod -x <file>`.

## Installieren

Zur Installation kann das Skript ausgeführt werden `install.sh`.

Verfügbare Umgebungen:

- Basis: Installieren Sie die Basisbibliotheken des Projekts.
- api: Installiere die für die API notwendigen Buchhandlungen.
- gui: Installiere die für die GUI notwendigen Buchhandlungen.
- dev: Installiere alle Bibliotheken des Projekts.

```sh
chmod -x ./scripts/install.sh
./scripts/install.sh <"branch"> <"environment">
```

> **Hinweis:** Die Parameter sind optional und können leer gelassen werden, dies installiert die Version des aktuellen Zweiges von `git` mit der Umwelt `dev`.

Es kann auch manuell installiert werden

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

Die Tests sind in das Projekt integriert und können über das Skript ausgeführt werden. `test.sh`.

```sh
chmod -x ./scripts/test.sh
./scripts/test.sh <"branch">
```

> **Hinweis:** Die Parameter sind optional und können leer gelassen werden, dies führt die Tests in der Version des aktuellen Zweiges von `git`.

Tests und Validierungen können auch manuell durchgeführt werden.

```sh
uv run --with pip-audit pip-audit --local
uv run ruff format .
uv run ruff check . --fix
uv run mypy src
uv run pytest tests --cov -q
```

## Durchführung

Die Software kann auf vier Wegen ausgeführt werden und kann zum Zeitpunkt der Ausführung parametrisiert werden.


| Option ΕΚ Description ΕΚ
|---|---|
| `-t, --text TEXT` Text zu übersetzen
| `-f, --file FILE` Zu übersetzende Datei (`.txt`, `.md`, `.json`) |
| `-o, --output DIR` Ausgabeverzeichnis für übersetzte Dateien (`name.<lang>.ext`) |
| `--override` Die Schlüssel werden auch in JSON-Dateien und Codeblöcke in Markdown übersetzt.
| `-s, --source LANG` Eingabesprachecode (Standard: `en`) |
| `-l, --targets LANGS` ● Ausgangssprachecodes durch Kommas getrennt (Beispiel: `es,fr,de`) |
| `-d, --device DEVICE` Zu führende Einrichtung (`cpu` or `cuda`) |
| `--api` API-Server starten
| `--gui` Startet das GUI-Fenster
| `--host HOST` API-Host ändern (Standard: `127.0.0.1`) |
| `--port PORT` Ändern Sie den API-Port (Standard: `8000`) |
| `-v, --verbose` ● Steigert die logging-Ebene
| `--version` Die Software-Version wird angezeigt.

> **Anmerkung:** Sicherstellen, dass Dateirechte zugewiesen werden `run.sh` mit `chmod -x ./scripts/run.sh` , um das Projekt von diesem Punkt aus auszuführen. Andernfalls ersetzen Sie den Befehl durch `uv run zabavytranslator`.


### CLI

Integrierte CLI, die die Übersetzung aus der Befehlszeile durchführt.

```sh
./scripts/run.sh -t "Hello world" -s en -l es,fr
./scripts/run.sh -t "Bonjour" -s fr -l en -d cpu
./scripts/run.sh -f ./note.md -s en -l es,fr -o ./out
./scripts/run.sh -f ./data.json -s en -l es -o ./out --override
```

> **Anmerkung:** der Parameter `-f/--file` erforderlich `-o/--output`.

### GUI

Legen Sie ein Fenster mit der grafischen Benutzeroberfläche ein.

```sh
./scripts/install.sh dev gui
./scripts/run.sh --gui
```

### API

Geben Sie den API-Server ein.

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

Wenn Sie die API in Anspruch nehmen, können Sie den Pfad eingeben [http://localhost:8000/](http://localhost:8000/) eine Basis-Website mit einer Übersetzungsschnittstelle.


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

## Über den Entwickler

<div align="center">

# Juan Esteban García Cardona.

### Spezialist für Software-Engineering & Elektronik-Ingenieur

<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/profile/light.jpg?raw=true#gh-light-mode-only" alt="Developer photo with dark background" width="200">
<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/profile/dark.jpg?raw=true#gh-dark-mode-only" alt="Developer photo with light background" width="200">

</div>

---

E-Ingenieur mit langjähriger Erfahrung in der Entwicklung und dem Design von Hardware und Software, mit einem besonderen Fokus auf eingebettete Systeme und Algorithmen.

Meine Vielseitigkeit basiert auf der Domäne verschiedener Programmiersprachen wie Python, C, C++ und Javascript sowie auf der Erstellung von Skripten und der Entwicklung von APIs.
Darüber hinaus habe ich eine solide Erfahrung in der Entwicklung Frontend, mit HTML, CSS und JavaScript und mit Frameworks wie Vue.js und React.

Meine Leidenschaft für die Programmierung spiegelt sich in meiner Fähigkeit wider, umfassende Softwarelösungen zu entwickeln, einschließlich kleiner Videospiele, und meiner Fähigkeit, mit Web-Technologien wie REST und SOAP zu arbeiten. Leidenschaftlich für Innovation und Forschung, wodurch ich mich in den neuesten technologischen Trends auf dem neuesten Stand halten kann. Meine Lern- und Teamarbeitsfähigkeit ermöglicht es mir, mich einfach an neue Umgebungen anzupassen und effizient an komplexen Projekten zu arbeiten.



Besuchen Sie mein [Portfolio](https://juanezcere.github.io/), um meine Projekte besser kennenzulernen.


Ich arbeite derzeit mit [Pimedica S.A.](https://pimedica.com/] zusammen.

Mit meinem Know-how habe ich Unternehmen entwickelt, wie

<div align="center">

[ <img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/companies/pimedica.png?raw=true" alt="Logo de Pimedica" width="70px">](https://pimedica.com/) &nbsp; înbsp; [ <img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/companies/k2k.png?raw=true" alt="Logo de K2K Solutions" width="70px">](https://k2ksLösungen.com/) &nbsp; &nbsp; [ <img src="https://githublacecere/juanezcercerplighti"[j/congitubxj/conj.conglabtubjetubs"

</div>

### Ansprechpartner

<div align="center">

[Telefonnummer](https://wa.me/12345667890) &nbsp; ЕООД &nbsp; ЕОД [E-Mail](mailto:juanezcere@gmail.com]

</div>

### Soziale Netzwerke

<div align="center">

[Page](https://juanezcere.github.io/) &nbsp; în &nbsp; în [GitHub](https://github.com/juanezcere) &nbsp; în &nbsp; în [LinkedIn](https://www.linkedin.com/in/juan-estban-garcia-cardona-2212238/) &nbsp; înbsp; în &nbsp; în [Youtube](https://www.youtube.com/@MrJuanezzz)

</div>

## Lizenz

**Zabavy** ist Open Source und ist unter [MIT](LICENSE] zugelassen.
