"""Domain exceptions for Zabavy Translator.

All infrastructure errors are wrapped in these domain-controlled exceptions
so the application layer never leaks implementation details (REQ-007).
"""


class ZabavyError(Exception):
    """Base class for all Zabavy Translator domain errors."""


class TranslationError(ZabavyError):
    """Raised when a translation operation fails.

    Wraps inference/model failures (e.g. PyTorch exceptions, missing model)
    into a domain-controlled error (REQ-007).
    """


class DocumentProcessError(ZabavyError):
    """Raised when reading, parsing or writing a document fails (REQ-007)."""
