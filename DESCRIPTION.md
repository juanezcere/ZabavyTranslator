# Zabavy Translator

## 1. Descripción del Proyecto
**Zabavy Translator** es una herramienta de software diseñada para la traducción automatizada de archivos de documentación en formato Markdown (`.md`) a múltiples idiomas de destino, ejecutando modelos de Inteligencia Artificial locales sobre CPU de forma privada y eficiente. 

Su propósito fundamental es garantizar la preservación estricta de la sintaxis y formateo de los documentos (bloques de código, tablas, listas e hipervínculos) sin enviar información a servicios de API de pago ni requerir conexión a internet tras la carga inicial. Construido bajo los principios de **Diseño Guiado por el Dominio (DDD)** y **SOLID**, Zabavy Translator está pensado para integrarse de forma fluida en flujos de desarrollo local y tuberías de integración continua (CI/CD) mediante GitHub Actions.

---

## 2. Información General del Proyecto
* **Nombre del Proyecto:** Zabavy Translator
* **Lenguaje y Versión:** Python 3.10+
* **Arquitectura:** Diseño Guiado por el Dominio (DDD) y Principios SOLID
* **Entorno de Ejecución:** Inferencia local en CPU (sin dependencias de API externas)
* **Integración Continua:** GitHub Actions Workflow

---

## 3. Definición del Dominio de Idiomas

El sistema manejará los idiomas a través de un `Enum` explícito de Python (`Language`):

* `AUTO`: Detección automática del idioma de origen (`"auto"`).
* `SPANISH`: Código ISO `"es"`.
* `ENGLISH`: Código ISO `"en"`.
* `FRENCH`: Código ISO `"fr"`.
* `GERMAN`: Código ISO `"de"`.
* `PORTUGUESE`: Código ISO `"pt"`.
* `ITALIAN`: Código ISO `"it"`.

---

## 4. Matriz Completa de Requerimientos y Criterios de Aceptación

| Identificador | Prioridad | Requerimiento | Criterios de Aceptación |
| :--- | :--- | :--- | :--- |
| **REQ-01** | **Alta** | **Arquitectura Base y Tipado (SOLID)**<br>Estructurar el sistema mediante inyección de dependencias, interfaces segregadas, tipado estricto y un enumerador de idiomas. | - Tipado estricto verificado mediante `typing` y variables escritas en `snake_case`.<br>- Intercambio de proveedores de traducción mediante inyección de dependencias sin alterar el núcleo de la aplicación.<br>- Cobertura de pruebas unitarias sobre los DTOs y modelos del módulo `core`. |
| **REQ-02** | **Alta** | **Inferencia Local con IA (Hugging Face)**<br>Integrar un modelo de Hugging Face capaz de ejecutarse en CPU local sin conexión a internet tras la descarga inicial. | - La inferencia no realiza peticiones HTTP tras la primera descarga.<br>- Carga diferida (*lazy loading*) del modelo en memoria RAM.<br>- Ejecución explícita bajo `torch.no_grad()` y asignación a CPU (`device="cpu"`). |
| **REQ-03** | **Alta** | **Traducción Multitarget**<br>Procesar la traducción de un texto o documento hacia múltiples idiomas de destino en una única ejecución. | - Retorna un `dict[Language, str]` con las traducciones asociadas.<br>- La falla en un idioma individual no interrumpe el procesamiento de los demás. |
| **REQ-04** | **Media** | **Auto-Detección de Idioma Origen**<br>Resolver automáticamente el idioma de origen cuando `source_language` sea igual a `Language.AUTO`. | - El idioma resuelto se registra explícitamente en el DTO de salida.<br>- La traducción se ejecuta de forma transparente tomando el idioma detectado como origen. |
| **REQ-05** | **Alta** | **Preservación de Sintaxis Markdown (.md)**<br>Extraer y traducir únicamente los nodos de texto plano sin alterar bloques de código, tablas ni enlaces. | - Bloques de código e imágenes conservan su contenido exacto.<br>- Los enlaces mantendrán su URL/ruta intacta, traduciendo únicamente su etiqueta visible `[texto]`.<br>- La estructura del AST se reconstruye sin pérdidas de marcado. |
| **REQ-06** | **Alta** | **Generación de Archivos de Salida**<br>Guardar los resultados traducidos en disco utilizando el patrón `<filename>_<idioma>.<extension>`. | - Archivo `/docs/manual.md` a `[ES, FR]` genera `/docs/manual_es.md` y `/docs/manual_fr.md`.<br>- Los archivos creados se escriben en disco con codificación UTF-8 estricta. |
| **REQ-07** | **Baja** | **Resiliencia y Manejo de Errores**<br>Capturar fallos de memoria, archivos faltantes o excepciones de PyTorch mediante errores de dominio controlados. | - Excepciones envueltas en `TranslationError` o `DocumentProcessError`.<br>- Error de lectura genera un mensaje descriptivo sin corromper la memoria. |
| **REQ-08** | **Alta** | **Logging por Niveles Operativos**<br>Registrar eventos del sistema categorizados por los niveles `DEBUG`, `INFO`, `WARNING`, `ERROR` y `CRITICAL`. | - `DEBUG`: Registra tensores e iteraciones internas.<br>- `INFO`: Registra inicio/fin de traducción, idioma detectado y archivos creados.<br>- `ERROR`/`CRITICAL`: Registra excepciones en inferencia, I/O o memoria. |
| **REQ-09** | **Media** | **Configuración Centralizada de Logger (SRP)**<br>Desacoplar la configuración de los *handlers* y formateadores del código interno del dominio. | - Cada módulo obtiene su instancia vía `logging.getLogger(__name__)`.<br>- El nivel global es parametrizable mediante la variable de entorno `LOG_LEVEL`. |
| **REQ-10** | **Baja** | **Automatización mediante GitHub Actions**<br>Implementar un flujo de CI/CD para ejecutar pruebas, linter y traducción automatizada de archivos Markdown al hacer *push*. | - Se activa en eventos `push` o `pull_request` a `main`.<br>- Instala dependencias, ejecuta linter y la suite completa de `pytest` (unitarios e integración).<br>- Ejecuta la traducción usando la caché de Hugging Face. |

---

## 5. Desglose Agile: Temas, Épicas, Historias de Usuario y Tareas

> **Regla de Definición de Listo (Definition of Done):** Una tarea no se dará por terminada hasta que su respectiva prueba unitaria o de integración haya sido escrita y ejecutada satisfactoriamente.

### TEMA 1: Arquitectura Base e Infraestructura del Core

#### ÉPICA 1: Diseño del Core y Configuración Base (SOLID)
* **Descripción:** Establecer las abstracciones, tipos de datos, DTOs, modelos y la estructura de registro de eventos para el sistema.

* **HU-01: Definición de Entidades del Core y Contratos (REQ-01)**
  * **Criterios de Aceptación:**
    * Todas las variables deben seguir el estándar `snake_case` y contar con type hints.
    * El enum `Language` en `types.py` debe mapear códigos estandarizados ISO.
    * Las interfaces en `application/` deben permitir inyección de dependencias sin acoplamiento.
    * Las pruebas unitarias correspondientes deben pasar al 100%.
  * **Tareas de Desarrollo:**
    1. Crear el enum `Language` con los atributos de código ISO en `core/types.py` y validar mediante prueba unitaria en `tests/unit/test_types.py`.
    2. Crear los DTOs y estructuras de datos en `core/models.py` y validar con pruebas unitarias en `tests/unit/test_models.py`.
    3. Definir la interfaz abstracta `ITranslatorProvider` en `application/translator_interface.py`.
    4. Definir la interfaz abstracta `IDocumentProcessor` en `application/document_interface.py`.

* **HU-02: Sistema de Logging Centralizado (REQ-08, REQ-09)**
  * **Criterios de Aceptación:**
    * Modificar el nivel de log mediante la variable `LOG_LEVEL` sin editar código.
    * Ninguna clase del core debe configurar *handlers* directamente.
    * Pruebas unitarias de emulación de logs ejecutadas con éxito.
  * **Tareas de Desarrollo:**
    1. Implementar el módulo `logger_config.py` con el formateador `[Timestamp][Level][Module]`.
    2. Instrumentar la captura de `logging.getLogger(__name__)` en las capas de aplicación.
    3. Crear y ejecutar prueba unitaria en `tests/unit/test_logger.py` para verificar la captura por niveles de log.

---

### TEMA 2: Motor de Inferencia y Traducción con IA

#### ÉPICA 2: Integración del Motor Local con Hugging Face
* **Descripción:** Implementar los proveedores concretos de traducción basados en modelos de IA ejecutables localmente en CPU.

* **HU-03: Proveedor de Traducción Local en CPU (REQ-02, REQ-03)**
  * **Criterios de Aceptación:**
    * El modelo no realiza peticiones externas una vez descargado en la caché local.
    * La inferencia se ejecuta forzadamente en CPU (`device="cpu"`) sin gradientes (`torch.no_grad()`).
    * El método `translate_batch` procesa la lista de idiomas destino retornando un diccionario de resultados.
    * Pruebas unitarias con mocks y pruebas de integración con el modelo en CPU ejecutadas con éxito.
  * **Tareas de Desarrollo:**
    1. Crear la clase `HuggingFaceProvider` en `infrastructure/providers/hugging_face_provider.py` implementando `ITranslatorProvider`.
    2. Configurar la carga diferida (*lazy loading*) del pipeline de PyTorch/Transformers.
    3. Implementar el mapeo de `Language` a las etiquetas del tokenizador.
    4. Agregar logs en nivel `DEBUG` para tensores e `INFO` para el tiempo de inferencia.
    5. Crear y superar pruebas unitarias con mocks en `tests/unit/test_hugging_face_provider.py`.
    6. Crear y superar prueba de integración real en CPU en `tests/integration/test_translation_pipeline.py`.

* **HU-04: Auto-Detección de Idioma Origen (REQ-04)**
  * **Criterios de Aceptación:**
    * Si el idioma de origen es `Language.AUTO`, el sistema identifica el idioma dominante del texto.
    * El idioma resuelto debe incluirse en el DTO de respuesta.
    * Pruebas de integración de auto-detección satisfactorias.
  * **Tareas de Desarrollo:**
    1. Integrar clasificador liviano de idioma en la fase previa a la tokenización.
    2. Propagar la resolución del idioma al flujo de salida.
    3. Implementar y validar prueba unitaria de detección en `tests/unit/test_language_detection.py`.
    4. Validar integración completa en `tests/integration/test_translation_pipeline.py`.

---

### TEMA 3: Procesamiento y Preservación de Archivos Markdown

#### ÉPICA 3: Procesador de Documentos Markdown (.md)
* **Descripción:** Analizar archivos `.md`, aislar el contenido traducible sin alterar la sintaxis y guardar los resultados formateados.

* **HU-05: Parsing y Preservación de Sintaxis AST (REQ-05)**
  * **Criterios de Aceptación:**
    * Bloques de código e hipervínculos no traducen sus comandos o URLs.
    * El árbol sintáctico (AST) reconstruido no pierde formateo ni indentación.
    * Pruebas unitarias sobre parsing de nodos aprobadas.
  * **Tareas de Desarrollo:**
    1. Implementar `MarkdownProcessor` en `infrastructure/processors/markdown_processor.py` derivado de `IDocumentProcessor`.
    2. Integrar la librería de AST de Markdown (`mistletoe` o `marko`).
    3. Crear la lógica de extracción de nodos de texto plano.
    4. Implementar la reconstrucción del documento con el texto traducido.
    5. Escribir y validar pruebas unitarias sobre el AST en `tests/unit/test_markdown_processor.py`.

* **HU-06: Persistencia y Gestión de Nombres de Salida (REQ-06, REQ-07)**
  * **Criterios de Aceptación:**
    * Generar archivos traducidos bajo el formato `<filename>_<idioma>.<extension>`.
    * Las excepciones de lectura/escritura deben ser capturadas y envueltas en `DocumentProcessError`.
    * Pruebas de integración de lectura/escritura en sistema de archivos temporales finalizadas con éxito.
  * **Tareas de Desarrollo:**
    1. Implementar la descomposición de rutas con `pathlib.Path`.
    2. Formatear el archivo de salida usando el código de idioma.
    3. Implementar la jerarquía de excepciones en `core/exceptions.py`.
    4. Agregar bloques `try/except` con logs de nivel `ERROR`.
    5. Crear y aprobar pruebas de integración I/O en `tests/integration/test_markdown_io.py`.

---

### TEMA 4: Automatización y CI/CD

#### ÉPICA 4: Integración Continua con GitHub Actions
* **Descripción:** Configurar los flujos de trabajo automatizados para validación de código y ejecución del traductor.

* **HU-07: Workflow de CI/CD para Traducción Automatizada (REQ-10)**
  * **Criterios de Aceptación:**
    * El workflow se ejecuta en `push` o `pull_request` a la rama `main`.
    * Ejecuta de forma aislada las suites de pruebas unitarias e integración.
    * Almacena en caché los modelos de Hugging Face para evitar re-descargas en el runner.
    * Ejecución satisfactoria en la tubería de GitHub.
  * **Tareas de Desarrollo:**
    1. Crear la carpeta `.github/workflows/` y el archivo `translate_markdown.yml`.
    2. Configurar los pasos de instalación de dependencias, linter (`flake8`) y ejecución de `pytest tests/unit/` y `pytest tests/integration/`.
    3. Configurar el paso de caché `actions/cache` para la carpeta `.cache/huggingface`.
    4. Configurar la acción de auto-commit para subir los archivos traducidos generados.
    5. Ejecutar corrida de prueba del workflow hasta obtener estado exitoso (*green build*).

---

## 6. Arquitectura del Sistema

El proyecto **Zabavy Translator** implementa una arquitectura multicapa basada en los principios de **Inversión de Dependencias (DIP)** y **Arquitectura Limpia / Hexagonal**, garantizando el desacoplamiento entre el núcleo del negocio (`core`) y la infraestructura técnica (modelos de IA y procesamiento de archivos).


+-----------------------------------------------------------------------+
|                         Capa de Presentación                          |
|                 (CLI / Punto de Entrada Main / GitHub Actions)         |
+-----------------------------------+-----------------------------------+
|
v
+-----------------------------------+-----------------------------------+
|                         Capa de Aplicación                            |
|                        (TranslationService)                           |
+-----------------+---------------------------------+-------------------+
|                                 |
v                                 v
+-----------------+-----------------+     +---------+-------------------+
| Interfaz application/:            |     | Interfaz application/:      |
| ITranslatorProvider               |     | IDocumentProcessor          |
+-----------------+-----------------+     +---------+-------------------+
^                                 ^
| (Implementa)                    | (Implementa)
+-----------------+-----------------+     +---------+-------------------+
| Infraestructura (providers/):     |     | Infraestructura (processors/):|
| HuggingFaceProvider               |     | MarkdownProcessor           |
| - Transformers / PyTorch (CPU)    |     | - Parser AST Markdown       |
+-----------------------------------+     +-----------------------------+

### Principios SOLID Aplicados
* **Single Responsibility Principle (SRP):** Cada módulo posee una única responsabilidad. La extracción de nodos Markdown no conoce cómo traducir textos, y el motor de traducción no conoce cómo guardar archivos.
* **Open/Closed Principle (OCP):** Nuevos formatos de archivo o nuevos motores de IA pueden agregarse creando nuevas implementaciones sin modificar el código existente.
* **Liskov Substitution Principle (LSP):** Cualquier implementación de `ITranslatorProvider` es 100% intercambiable sin romper el comportamiento del servicio principal.
* **Interface Segregation Principle (ISP):** Las interfaces en `application/` son pequeñas y específicas, evitando forzar a las clases a implementar métodos innecesarios.
* **Dependency Inversion Principle (DIP):** Las capas de aplicación dependen únicamente de abstracciones (interfaces), nunca de librerías concretas como `torch` o `mistletoe`.

---

## 7. Estructura de Archivos del Proyecto

La estructura de directorios sigue las convenciones profesionales para proyectos de Python modernos, separando estrictamente el `core`, las interfaces de `application`, los `providers` de infraestructura y la suite de pruebas entre `unit` e `integration`:

zabavy_translator/
│
├── .github/
│   └── workflows/
│       └── translate_markdown.yml   # Workflow de GitHub Actions (CI/CD)
│
├── src/
│   └── zabavy_translator/
│       ├── init.py
│       ├── main.py                   # CLI y punto de entrada principal
│       │
│       ├── core/                     # Capa del Core / Dominio puro
│       │   ├── init.py
│       │   ├── types.py              # Enum de Idiomas (Language) y tipos
│       │   ├── models.py             # DTOs y Modelos de datos del dominio
│       │   └── exceptions.py         # Excepciones personalizadas del core
│       │
│       ├── application/              # Contratos e Interfaces de la Aplicación
│       │   ├── init.py
│       │   ├── translator_interface.py
│       │   └── document_interface.py
│       │
│       ├── services/                 # Capa de Aplicación (Orquestación)
│       │   ├── init.py
│       │   └── translation_service.py
│       │
│       └── infrastructure/           # Capa de Infraestructura (Implementaciones)
│           ├── init.py
│           ├── logging/
│           │   ├── init.py
│           │   └── logger_config.py  # Configuración del logger central
│           ├── providers/            # Proveedores de Traducción
│           │   ├── init.py
│           │   └── hugging_face_provider.py
│           └── processors/           # Procesadores de Documentos
│               ├── init.py
│               └── markdown_processor.py
│
├── tests/                            # Suite de Pruebas
│   ├── unit/                         # Pruebas Unitarias (Aisladas con Mocks)
│   │   ├── init.py
│   │   ├── test_types.py
│   │   ├── test_models.py
│   │   ├── test_logger.py
│   │   ├── test_hugging_face_provider.py
│   │   └── test_markdown_processor.py
│   │
│   └── integration/                  # Pruebas de Integración (Real I/O y CPU)
│       ├── init.py
│       ├── test_translation_pipeline.py
│       └── test_markdown_io.py
│
├── .env.example                      # Ejemplo de variables de entorno (LOG_LEVEL)
├── .gitignore                        # Exclusiones de Git (caché, venv, model_weights)
├── pyproject.toml                    # Configuración de herramientas y dependencias
├── README.md                         # Documentación pública del proyecto
└── requirements.txt                  # Lista de dependencias de Python





