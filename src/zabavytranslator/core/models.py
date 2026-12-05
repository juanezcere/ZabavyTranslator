from dataclasses import dataclass, field

from zabavytranslator.core.enums import LanguageType


@dataclass(frozen=True)
class App:
    name: str
    title: str
    version: str = "0.1.0"
    description: str = ""
    environment: str = "dev"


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


@dataclass
class PipelinePayload:
    request: TranslationRequest = field(default_factory=TranslationRequest)
    result: dict[LanguageType, TranslationResult] = field(default_factory=dict)
