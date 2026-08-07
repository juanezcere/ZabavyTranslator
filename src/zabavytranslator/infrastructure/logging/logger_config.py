"""Centralized logging configuration (REQ-008, REQ-009).

The core/domain layer never configures handlers; only this module does. Each
module obtains its logger via ``logging.getLogger(__name__)`` and the global
level is driven by the ``LOG_LEVEL`` environment variable.
"""

from __future__ import annotations

import logging
import os
from typing import Final

_LOG_FORMAT: Final = "[%(asctime)s][%(levelname)s][%(name)s] %(message)s"
_DATE_FORMAT: Final = "%Y-%m-%dT%H:%M:%S%z"

_VALID_LEVELS: Final[frozenset[str]] = frozenset(
    {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
)


def _resolve_log_level(env_level: str | None) -> int:
    """Resolve the configured ``LOG_LEVEL`` to a logging level.

    Falls back to :data:`logging.INFO` when unset or invalid, logging a
    warning for invalid values.
    """
    if env_level is None:
        return logging.INFO
    upper = env_level.upper()
    if upper in _VALID_LEVELS:
        return getattr(logging, upper)
    logging.getLogger(__name__).warning(
        "Invalid LOG_LEVEL %r, falling back to INFO", env_level
    )
    return logging.INFO


def configure_logging(level: int | str | None = None) -> None:
    """Configure the root logger handler, formatter and level (REQ-009).

    Args:
        level: Optional logging level. When ``None``, it is resolved from the
            ``LOG_LEVEL`` environment variable.
    """
    resolved: int
    if level is None:
        resolved = _resolve_log_level(os.getenv("LOG_LEVEL"))
    elif isinstance(level, str):
        resolved = _resolve_log_level(level)
    else:
        resolved = level

    root = logging.getLogger()
    root.setLevel(resolved)

    handler = logging.StreamHandler()
    handler.setLevel(resolved)
    handler.setFormatter(
        logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)
    )
    if root.handlers:
        root.handlers.clear()
    root.addHandler(handler)