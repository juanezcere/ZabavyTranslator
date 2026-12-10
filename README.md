<div align="center">

# Zabavy Translator

Traductor de texto usando modelos locales de MarianMT Hugging Face (en CPU o CUDA).

### **✨ By Juanez ✨**

![tests](https://github.com/pynecone-io/pynecone/actions/workflows/integration.yml/badge.svg)
![versions](https://img.shields.io/pypi/pyversions/reflex.svg)
[![Documentation](https://img.shields.io/badge/Documentation%20-Introduction%20-%20%23007ec6)](https://reflex.dev/docs/getting-started/introduction)

</div>

---

<div align="center">

🇪🇸 [Español](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.es.md) |
🇺🇸 [English](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.en.md) |
🇩🇪 [Deutsch](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.de.md) |
🇮🇹 [Italiano](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.it.md) |
🇫🇷 [Français](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.fr.md) |
🇧🇷 [Português](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.pt.md) |
🇨🇳 [简体中文](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.cn.md) |
🇯🇵 [日本語](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.jp.md) |
🇰🇷 [한국어](https://github.com/juanezcere/ZabavyTranslator/blob/main/docs/README.kr.md) |

</div>

---

## 📑 Descripción

Este proyecto busca tener un servicio de traducción rápido, local y desconectado de internet.

Permite la traducción de texto y archivos con formato `.txt`, `.md`, `.json`. Los archivos de salida son escritos en `-o/--output` como `name.<lang>.ext`.

Corre localmente con modelos de `transformers` + PyTorch (`Helsinki-NLP/opus-mt-{source}-{target}`).

Puede usarse por medio de cuatro interfaces:

- **GUI**: Interfaz gráfica de usuario en ventana.
- **CLI**: Interfaz de terminal para el usuario.
- **API**: Interfaz de comunicación de aplicaciones.
- **WEB**: Interfaz web servida por el API.

> **Nota:** La calidad y disponibilidad de la traducción depende del par de modelo seleccionado para MarianMT (`Helsinki-NLP/opus-mt-{source}-{target}`).

## 📝 Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## ⚡ Permisos

La carpeta 📁 `scripts` contiene unas piezas de código que realizan diferentes acciones:

- `run.sh`: Ejecuta el software.
- `test.sh`: Ejecuta las validaciones del software.
- `install.sh`: Installs the dependencies of the project.
- `deploy.sh`: Despliega los cambios a la rama descrita.

> **Nota:** Es necesario dar permisos de ejecución a los archivos para ejecutarlos `chmod -x <file>`.

## ⚙️ Instalación

Para instalar puede ejecutarse el script `install.sh`.

Ambientes disponibles:

- base: Instala las librerías base del proyecto.
- api: Instala las librerías necesarias para el API.
- gui: Instala las librerías necesarias para la GUI.
- dev: Instala todas las librerías del proyecto.

```sh
chmod -x ./scripts/install.sh
./scripts/install.sh <"branch"> <"environment">
```

> **Nota:** Los parámetros son opcionales y pueden dejarse vacios, esto instalará la versión de la rama actual de `git` con el ambiente `dev`.

También puede ser instalado manualmente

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

## 🫧 Test

Las pruebas se encuentran integradas en el proyecto y pueden ser ejecutadas por medio del script `test.sh`.

```sh
chmod -x ./scripts/test.sh
./scripts/test.sh <"branch">
```

> **Nota:** Los parámetros son opcionales y pueden dejarse vacios, esto realizará las pruebas en la versión de la rama actual de `git`.

También pueden realizarse las pruebas y validaciones manualmente

```sh
uv run --with pip-audit pip-audit --local
uv run ruff format .
uv run ruff check . --fix
uv run mypy src
uv run pytest tests --cov -q
```

## 💻 Ejecución

Ejecutar el software puede llevarse a cabo por cuatro vías, y puede ser parametrizada al momento de ejecutarse.


| Option | Description |
|---|---|
| `-t, --text TEXT` | Texto a traducir |
| `-f, --file FILE` | Archivo a traducir (`.txt`, `.md`, `.json`) |
| `-o, --output DIR` | Directorio de salida para archivos traducidos (`name.<lang>.ext`) |
| `--override` | También se traducen las llaves en archivos JSON y los bloques de código en Markdown |
| `-s, --source LANG` | Código de lenguaje de entrada (Por defecto: `en`) |
| `-l, --targets LANGS` | Códigos de lenguaje de salida separado por comas (Ejemplo: `es,fr,de`) |
| `-d, --device DEVICE` | Dispositivo a ejecutar (`cpu` or `cuda`) |
| `--api` | Inicia el servidor del API |
| `--gui` | Inicia la ventana de GUI |
| `--host HOST` | Cambia el host del API (Por defecto: `127.0.0.1`) |
| `--port PORT` | Cambia el port del API (Por defecto: `8000`) |
| `-v, --verbose` | Incrementa el nivel de logging |
| `--version` | Muestra la versión del software |

> **Nota:** Asegurar la asignación de permisos del archivo `run.sh` con `chmod -x ./scripts/run.sh` para ejecutar el proyecto desde este punto. De lo contrario reemplace el comando por `uv run zabavytranslator`.


### CLI

CLI integrado que realiza la traducción desde la linea de comandos.

```sh
./scripts/run.sh -t "Hello world" -s en -l es,fr
./scripts/run.sh -t "Bonjour" -s fr -l en -d cpu
./scripts/run.sh -f ./note.md -s en -l es,fr -o ./out
./scripts/run.sh -f ./data.json -s en -l es -o ./out --override
```

> **Nota:** el parámetro `-f/--file` requiere `-o/--output`.

### GUI

Instancia una ventana con la interfaz gráfica de usuario.

```sh
./scripts/install.sh dev gui
./scripts/run.sh --gui
```

### API

Instancia el servidor de API.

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

Al instanciar el API se podrá ingresar a la ruta [http://localhost:8000/](http://localhost:8000/) se mostrará una página web básica con una interfaz de traducción.


## 📁 Project structure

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

## 👨‍💻 Acerca del desarrollador

<div align="center">

# Juan Esteban García Cardona.

### Especialista en Ingeniería de Software & Ingeniero Electrónico

<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/profile/light.jpg?raw=true#gh-light-mode-only" alt="Developer photo with dark background" width="200">
<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/profile/dark.jpg?raw=true#gh-dark-mode-only" alt="Developer photo with light background" width="200">

</div>

---

✨ Ingeniero electrónico con amplia experiencia en desarrollo y diseño de hardware y software, con un enfoque especial en sistemas embebidos y algoritmos.

⚡ Mi versatilidad se basa en el dominio de diversos lenguajes de programación como Python, C, C++ y Javascript, así como en la creación de scripts y el desarrollo de APIs.
Además, poseo una sólida experiencia en el desarrollo frontend, utilizando HTML, CSS y JavaScript, y trabajando con frameworks como Vue.js y React.

💻 Mi pasión por la programación se refleja en mi capacidad para desarrollar soluciones integrales de software, incluyendo pequeños videojuegos, y mi habilidad para trabajar con tecnologías web, como API REST y SOAP. Apasionado por la innovación y la investigación, lo que me permite mantenerme actualizado en las últimas tendencias tecnológicas. Mi capacidad de aprendizaje y trabajo en equipo me permiten adaptarme fácilmente a nuevos entornos y colaborar eficientemente en proyectos complejos.



📄 Visita mi [portafolio](https://juanezcere.github.io/) para conocer mejor mis proyectos.


🌱 Actualmente estoy trabajando con [PiMedica S.A.](https://pimedica.com/).

💼 Con mis conocimientos he desarrollado en empresas como

<div align="center">

[<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/companies/pimedica.png?raw=true" alt="Logo de PiMedica" width="70px">](https://pimedica.com/) &nbsp; |  &nbsp; [<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/companies/k2k.png?raw=true" alt="Logo de K2K Soluciones" width="70px">](https://k2ksoluciones.com/) &nbsp; |  &nbsp; [<img src="https://github.com/juanezcere/juanezcere.github.io/blob/main/images/companies/taclla.png?raw=true" alt="Logo de Taclla" width="70px">](https://taclla.com/)

</div>

### Contacto

<div align="center">

💬 [Número telefónico](https://wa.me/12345667890) &nbsp; |  &nbsp; 📫 [Correo electrónico](mailto:juanezcere@gmail.com)

</div>

### Redes sociales

<div align="center">

📄 [Page](https://juanezcere.github.io/) &nbsp; | &nbsp; 📂 [GitHub](https://github.com/juanezcere) &nbsp; | &nbsp; 🔭 [LinkedIn](https://www.linkedin.com/in/juan-esteban-garcia-cardona-221222238/) &nbsp; | &nbsp; 👨‍💻 [Youtube](https://www.youtube.com/@MrJuanezzz)

</div>

## Licencia

**Zabavy** es de código abierto y está licenciado bajo [MIT](LICENSE).
