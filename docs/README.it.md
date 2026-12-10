<div align="center">

# Zabavy Translator

Traduttore di testo utilizzando modelli locali di MarianMT Hugging Face (in CPU o CUDA).

### **** By Juanez *

![tests](https://github.com/pynecone-io/pynecone/actions/workflows/integration.yml/badge.svg)
![versions](https://img.shields.io/pypi/pyversions/reflex.svg)
[![Documentation](https://img.shields.io/badge/Documentation%20-Introduction%20-%20%23007ec6)](https://reflex.dev/docs/getting-started/introduction)

</div>

---

<div align="center">

[Español](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.es.md)
[English](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.en.md)
[Deutsch](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.de.md)
[Italiano](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.it.md)
[Français](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.fr.md)
[Português](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.pt.md)
più vicino al punto di accesso all'informazione e all'informazione;
colui che si trova in una situazione analoga a quella di cui al paragrafo 1 del presente articolo può essere considerato un'impresa ai sensi dell'articolo 107, paragrafo 3, lettera b), del TFUE.
più vicino al punto di accesso all'informazione e all'informazione;

</div>

---

## Spiegazione

Questo progetto cerca di avere un servizio di traduzione veloce, locale e offline da internet.

Consente la traduzione di testo e file formattati `.txt`, `.md`, `.json`. I file di output sono scritti in `-o/--output` come `name.<lang>.ext`.

Corre localmente con modelli di `transformers` + PyTorch (`Helsinki-NLP/opus-mt-{source}-{target}`).

Può essere utilizzato per mezzo di quattro interfacce:

- **GUI**: Interfaccia utente grafica in finestra.
- **CLI**: Interfaccia terminale per l'utente.
- **API**: Interfaccia di comunicazione delle applicazioni.
- **WEB**: Interfaccia web servita dall'API.

> **Nota:** La qualità e la disponibilità della traduzione dipendono dalla coppia di modello selezionata per MarianMT (`Helsinki-NLP/opus-mt-{source}-{target}`).

## ~ Requirements ~

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## - Permesso.

La cartella } `scripts` contiene pezzi di codice che svolgono diverse azioni:

- `run.sh`: Eseguire il software.
- `test.sh`: Esegui le validazioni del software.
- `install.sh`: Installs the dipendecies of the project.
- `deploy.sh`: Spiega le modifiche al ramo descritto.

> **Nota:** È necessario dare autorizzazioni di esecuzione ai file per eseguirli `chmod -x <file>`.

## Installazioni

Per installare lo script può essere eseguito `install.sh`.

Ambienti disponibili:

- base: Installa le librerie base del progetto.
- api: Installa le librerie necessarie per l'API.
- gui: Installa le librerie necessarie per la GUI.
- dev: Installa tutte le librerie del progetto.

```sh
chmod -x ./scripts/install.sh
./scripts/install.sh <"branch"> <"environment">
```

> **Nota:** I parametri sono opzionali e possono essere lasciati vuoti, questo installerà la versione del ramo corrente di `git` con l'ambiente `dev`.

Può anche essere installato manualmente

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

## Il test è stato effettuato in due fasi.

Le prove sono integrate nel progetto e possono essere eseguite tramite lo script `test.sh`.

```sh
chmod -x ./scripts/test.sh
./scripts/test.sh <"branch">
```

> **Nota:** I parametri sono opzionali e possono essere lasciati vuoti, questo realizzerà i test nella versione del ramo corrente di `git`.

I test e le validazioni possono essere effettuati anche manualmente

```sh
uv run --with pip-audit pip-audit --local
uv run ruff format .
uv run ruff check . --fix
uv run mypy src
uv run pytest tests --cov -q
```

## L'esecuzione

Eseguire il software può essere eseguito in quattro modi, e può essere parametrizzato al momento dell'esecuzione.


| Option  bambino Description
|---|---|
| `-t, --text TEXT` Il testo da tradurre è il seguente:
| `-f, --file FILE` • Archivio da tradurre (`.txt`, `.md`, `.json`) |
| `-o, --output DIR` Directory di output per i file tradotti (`name.<lang>.ext`) |
| `--override` Le chiavi vengono tradotte anche in file JSON e blocchi di codice in Markdown.
| `-s, --source LANG` Codice del linguaggio di input (Per impostazione predefinita: `en`) |
| `-l, --targets LANGS` Codice del linguaggio di uscita separato da virgole (Esempio: `es,fr,de`) |
| `-d, --device DEVICE` Il dispositivo da eseguire (`cpu` o `cuda`) |
| `--api` Inizia il server dell'API
| `--gui` Inizia la finestra GUI
| `--host HOST` Cambia l'host dell'API (Per impostazione predefinita: `127.0.0.1`) |
| `--port PORT` Cambia il port dell'API (Per impostazione predefinita: `8000`) |
| `-v, --verbose` Ingrandisce il livello di logging.
| `--version` Visualizza la versione del software

> **Nota:** Assicurare l'assegnazione delle autorizzazioni del file `run.sh` con `chmod -x ./scripts/run.sh` per eseguire il progetto da questo punto. Altrimenti sostituire il comando da `uv run zabavytranslator`.


### CLI

CLI integrato che esegue la traduzione dalla riga di comando.

```sh
./scripts/run.sh -t "Hello world" -s en -l es,fr
./scripts/run.sh -t "Bonjour" -s fr -l en -d cpu
./scripts/run.sh -f ./note.md -s en -l es,fr -o ./out
./scripts/run.sh -f ./data.json -s en -l es -o ./out --override
```

> **Nota:** il parametro `-f/--file` richiesta `-o/--output`.

### GUI

Installa una finestra con l'interfaccia utente grafica.

```sh
./scripts/install.sh dev gui
./scripts/run.sh --gui
```

### API

Stabilisco il server delle API.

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

Su richiesta dell'API è possibile accedere al percorso [http://localhost:8000/](http://localhost:8000/) verrà visualizzato un sito web di base con un'interfaccia di traduzione.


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

## Per quanto riguarda lo sviluppatore

<div align="center">

# Juan Esteban García Cardona.

### Specialista in Ingegneria Software & Ingegnere Elettronico

<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/profile/light.jpg?raw=true#gh-light-mode-only" alt="Developer photo with dark background" width="200">
<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/profile/dark.jpg?raw=true#gh-dark-mode-only" alt="Developer photo with light background" width="200">

</div>

---

Ingegnere elettronico con ampia esperienza nello sviluppo e nella progettazione di hardware e software, con particolare attenzione ai sistemi incorporati e agli algoritmi.

La mia versatilità si basa sul dominio di diversi linguaggi di programmazione come Python, C, C++ e Javascript, nonché sulla creazione di script e lo sviluppo di API.
Inoltre, ho una solida esperienza nello sviluppo frontend, utilizzando HTML, CSS e JavaScript, e lavorando con frameworks come Vue.js e React.

La mia passione per la programmazione si riflette nella mia capacità di sviluppare soluzioni software complete, compresi i piccoli videogiochi, e la mia capacità di lavorare con le tecnologie web, come API REST e SOAP. Appassionato dall'innovazione e dalla ricerca, questo mi permette di rimanere aggiornato sulle ultime tendenze tecnologiche. La mia capacità di apprendimento e lavoro di squadra mi permette di adattarsi facilmente a nuovi ambienti e collaborare efficacemente in progetti complessi.



Visita il mio [portafoglio](https://juanezcere.github.io/) per conoscere meglio i miei progetti.


Attualmente sto lavorando con [Pimedica S.A.](https://pimedica.com/).

Con le mie conoscenze ho sviluppato in aziende come

<div align="center">

[]-img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/companies/pimedica.png?raw=true" alt="Logo di PiMedica" width="70px">](https://pimedica.com/) &nbsp; &nbsp;  termining?raw=true" alt

</div>

### Contatto

<div align="center">

[Numero di telefono](https://wa.me/12345667890) &nbsp;  suddetto &nbsp; [E-mail](mailto:juanezcere@gmail.com)

</div>

### Reti sociali

<div align="center">

[Page](https://juanezcere.github.io/) &nbsp;  suddetto &nbsp; [GitHub](https://github.com/juanezcere) &nbsp;  suddetto &nbsp; [LinkedIn](https://www.linkedin.com/in/juan-esteban-garcia-cardona-221222238/) &nbsp; &nbsp; [Youtube](https://www.youtube.com/@MrJuanezzz)

</div>

## Licenza

**Zabavy** è open source ed è sotto licenza [MIT](LICENSE).
