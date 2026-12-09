from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from zabavytranslator.core.enums import LanguageType


@dataclass(frozen=True)
class App:
    name: str
    title: str
    version: str = "0.1.0"
    description: str = ""
    environment: str = "dev"
    path: str = "./data/"


@dataclass(frozen=False)
class TranslationResult:
    target: LanguageType
    result: str


@dataclass(frozen=True)
class TranslationRequest:
    text: str = ""
    source: LanguageType = LanguageType.English
    targets: list[LanguageType] = field(default_factory=list)
    device: str | None = None
    file_path: Path | None = None
    output_dir: Path | None = None
    override: bool = False


@dataclass
class TranslationPayload:
    request: TranslationRequest = field(default_factory=TranslationRequest)
    result: dict[LanguageType, TranslationResult] = field(default_factory=dict)


@dataclass(frozen=True)
class TranslatorConfig:
    target: LanguageType
    model: Any = None
    tokenizer: Any = None
    device: str = "cpu"


@dataclass
class FileTranslationJob:
    source_path: Path
    output_dir: Path
    source_language: LanguageType
    targets: list[LanguageType]
    device: str | None = None
    override: bool = False
    original_content: str = ""
    chunks: list[str] = field(default_factory=list)
    translated_chunks: dict[LanguageType, list[str]] = field(default_factory=dict)
    results: dict[LanguageType, str] = field(default_factory=dict)
