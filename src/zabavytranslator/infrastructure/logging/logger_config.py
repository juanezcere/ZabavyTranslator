"""Centralized logging configuration (REQ-008, REQ-009).

The core/domain layer never configures handlers; only this module does. Each
module obtains its logger via ``logging.getLogger(__name__)`` and the global
level is driven by the ``LOG_LEVEL`` environment variable.

Logs go to a per-execution file ``<APP_NAME>_<AAAAMMDD_HHMMSS>.log`` under a
Linux log directory. The default directory is
``~/.local/share/zabavytranslator/logs`` (XDG data home); it can be overridden
with the ``ZABAVY_LOG_DIR`` environment variable.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Final

_APP_NAME: Final = "zabavytranslator"
_LOG_FORMAT: Final = "[%(asctime)s][%(levelname)s][%(name)s] %(message)s"
_DATE_FORMAT: Final = "%Y-%m-%dT%H:%M:%S%z"
_FILE_DATE_FORMAT: Final = "%Y%m%d_%H%M%S"
_DEFAULT_LOG_DIR: Final = Path.home() / ".local" / "share" / _APP_NAME / "logs"
_LOG_DIR_ENV: Final = "ZABAVY_LOG_DIR"

_VALID_LEVELS: Final[frozenset[str]] = frozenset(
    {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
)


def _log_dir() -> Path:
    """Resolve the directory where per-execution log files are written.

    Uses ``ZABAVY_LOG_DIR`` when set, falling back to the XDG-style default.
    """
    env_dir = os.getenv(_LOG_DIR_ENV)
    return Path(env_dir).expanduser() if env_dir else _DEFAULT_LOG_DIR


def _log_filepath(now: datetime) -> Path:
    """Build the per-execution log file path."""
    filename = f"{_APP_NAME}_{now.strftime(_FILE_DATE_FORMAT)}.log"
    return _log_dir() / filename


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

    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(resolved)
    stream_handler.setFormatter(
        logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)
    )

    file_path = _log_filepath(datetime.now().astimezone())
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(file_path, encoding="utf-8")
    file_handler.setLevel(resolved)
    file_handler.setFormatter(
        logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)
    )

    if root.handlers:
        root.handlers.clear()
    root.addHandler(stream_handler)
    root.addHandler(file_handler)