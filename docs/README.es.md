<div alline="center">

# Zabavy Traductor

Traductor de texto sin conexión usando modelos locales de Hugging Face MarianMT (CPU o CUDA).

</div>

## Lo que hace

- Traduce texto plano o archivos soportados de un idioma de origen a uno o más idiomas de destino.
- Ejecuta localmente con `transformers` + PyTorch (`Helsinki-NLP/opus-mt-{source}-{target}` modelos).
- Expone tres modos de entrada: CLI, FastAPI API y una interfaz gráfica de escritorio PySide6.
- Escribe registros de ejecución a un archivo de registro local.

### Traducción de archivos

- Formatos compatibles: `.txt`, `.md`, `.json`.
- Los archivos de salida se escriben en `-o/--output` como `name.<lang>.ext`.
- La traducción se realiza por trozos (basados en párrafo/bloque) y los modelos se cargan una vez por idioma de destino.
- El comportamiento predeterminado preserva las claves JSON y el código Markdown vallas/código en línea; `--override` los traduce también.

## Necesidades

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## Configuración

```bash
uv sync
```

Extras opcionales:

```bash
uv sync --extra api
uv sync --extra gui
```

La primera traducción para un par de idiomas descarga el correspondiente modelo Hugging Face. Después de eso, los modelos en caché se pueden utilizar sin conexión.

## Uso de CLI

```bash
uv run zabavytranslator -t "Hello world" -s en -l es,fr
uv run zabavytranslator -t "Bonjour" -s fr -l en -d cpu
uv run zabavytranslator -f ./note.md -s en -l es,fr -o ./out
uv run zabavytranslator -f ./data.json -s en -l es -o ./out --override
uv run zabavytranslator --api --host 127.0.0.1 --port 8000
uv run zabavytranslator --gui
```

| Opción  Descripción
|---|---|
| `-t, --text TEXT` Texto de entrada para traducir
| `-f, --file FILE` Archivo de entrada para traducir (`.txt`, `.md`, `.json`) |
| `-o, --output DIR` Directorio de salida para archivos traducidos (`name.<lang>.ext`) |
| `--override` También traducir las teclas JSON y los bloques de código Markdown / código en línea
| `-s, --source LANG` Código del idioma de origen (por defecto: `en`) |
| `-l, --targets LANGS` Códigos de idioma de destino separados por comas (ejemplo: `es,fr,de`) |
| `-d, --device DEVICE` Desactivación del dispositivo (`cpu` o `cuda`) |
| `--api` Iniciar el servidor FastAPI
| `--gui` Iniciar la interfaz gráfica de escritorio
| `--host HOST` API host (predeterminado: `127.0.0.1`) |
| `--port PORT` puerto API (por defecto: `8000`) |
| `-v, --verbose` Aumenta la verbosidad del logaritmo
| `--version` Mostrar la versión

Los códigos de idioma soportados se definen en `src/zabavytranslator/core/enums.py` (`LanguageType`).

## API

Inicie el servidor:

```bash
uv run zabavytranslator --api
```

Puntos finales:

- `GET /health` → `{"status":"ok"}`
- `POST /translate`

Órgano encargado de la solicitud:

```json
{
  "source_text": "Hello world",
  "source_language": "en",
  "target_languages": ["es", "fr"],
  "device_name": "cpu"
}
```

## Interfaz gráfica

```bash
uv sync --extra gui
uv run zabavytranslator --gui
```

La GUI permite seleccionar el idioma de origen, los idiomas de destino, el dispositivo y el texto de entrada, y luego muestra los resultados de la traducción.

## Registro

- La configuración del registrador vive en `src/zabavytranslator/logger.py`.
- Directorio de registro predeterminado: `~/.local/share/zabavytranslator/logs`.
- Cada registrador configurado escribe en consola (`stderr`) y a un temporizador `.log` archivo.
- El nivel predeterminado es `INFO`; `-v` cambia el nivel del registrador CLI en tiempo de ejecución.

## Desarrollo

```bash
uv run pytest -q
uv run ruff check .
```

Configuración del proyecto: `pyproject.toml` (pytest/ruff/coverage settings). El objetivo de cobertura está configurado como `fail_under = 80`.

## Estructura del proyecto

```text
src/zabavytranslator/
  core/            enums, models, ports
  infrastructure/  translation factory/execution and text translator command
  presentation/    cli, api, gui
  env.py           environment variable loading
  logger.py        logging setup
  main.py          application entry point
tests/
  unit/            unit tests (mocked; no model download)
```

## Notas

- `-f/--file` requiere `-o/--output`.
- Calidad/disponibilidad de la traducción depende del par de modelos MarianMT seleccionado (`Helsinki-NLP/opus-mt-{source}-{target}`).
- La salida JSON se re-serializa (el formato/identificación puede cambiar) pero los datos se conservan.
- No se compromete `.env` archivos o datos de tiempo de ejecución local.
