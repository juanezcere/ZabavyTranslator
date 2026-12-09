"""Logging configuration for the application."""

import logging
import sys
from datetime import datetime
from os import getpid
from pathlib import Path
from socket import gethostname
from typing import Any
from uuid import uuid4

DEFAULT_LOG_LEVEL = logging.WARNING
DEFAULT_LOG_DIR = Path.home() / ".local" / "share" / "zabavytranslator" / "logs"

LOG_CONSOLE_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
LOG_FILE_FORMAT = (
    "%(asctime)s.%(msecs)03d | %(levelname)-8s | %(name)s | "
    "pid=%(process)d:%(threadName)s | %(filename)s:%(lineno)d | %(message)s"
)
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_LEVEL_NAMES = {
    "CRITICAL": logging.CRITICAL,
    "FATAL": logging.CRITICAL,
    "ERROR": logging.ERROR,
    "WARNING": logging.WARNING,
    "WARN": logging.WARNING,
    "INFO": logging.INFO,
    "DEBUG": logging.DEBUG,
    "NOTSET": logging.NOTSET,
}


def get_instance_id() -> str:
    hostname = gethostname()[:10]
    pid = getpid()
    suffix = uuid4().hex[:6]
    return f"{hostname}-{pid}-{suffix}"


def add_console_handler(
    log_format: str = LOG_CONSOLE_FORMAT, date_format: str = LOG_DATE_FORMAT
) -> logging.StreamHandler:
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(fmt=log_format, datefmt=date_format))
    return handler


def add_file_handler(
    log_file: Path, log_format: str = LOG_FILE_FORMAT, date_format: str = LOG_DATE_FORMAT
) -> logging.FileHandler:
    handler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter(fmt=log_format, datefmt=date_format))
    return handler


def configure_logging(
    name: str,
    level: int = DEFAULT_LOG_LEVEL,
    path: Path = DEFAULT_LOG_DIR,
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)

    console_handler = add_console_handler()
    console_handler.setLevel(level)
    logger.addHandler(console_handler)

    path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = path / f"{name}_{timestamp}_{get_instance_id()}.log"
    file_handler = add_file_handler(log_file)
    file_handler.setLevel(logging.DEBUG)
    logger.addHandler(file_handler)

    file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
    active_log_file = Path(file_handlers[-1].baseFilename) if file_handlers else None
    logger.debug(
        "Logging configured: level=%s file=%s",
        logging.getLevelName(level),
        active_log_file,
    )
    return logger


def list_loggers(keyword: str | None = None) -> dict[str, logging.Logger]:
    logger_map: dict[str, Any] = logging.root.manager.loggerDict
    active_loggers: dict[str, logging.Logger] = {}
    if keyword:
        keyword = keyword.lower()

    logger_name: str
    logger_entry: object
    for logger_name, logger_entry in sorted(logger_map.items()):
        if keyword and logger_name.lower().find(keyword) < 0:
            continue
        if isinstance(logger_entry, logging.Logger):
            active_loggers[logger_name] = logger_entry

    return active_loggers


def set_loggers_level(level: int = DEFAULT_LOG_LEVEL) -> None:
    root_logger: logging.Logger = logging.getLogger()
    root_logger.setLevel(level)
    print(
        f"root | level={logging.getLevelName(root_logger.level)} | "
        f"handlers={len(root_logger.handlers)}"
    )

    logger_name: str
    logger_instance: logging.Logger
    for logger_name, logger_instance in list_loggers().items():
        logger_instance.setLevel(level)
        effective_name: str = logging.getLevelName(logger_instance.getEffectiveLevel())
        own_name: str = logging.getLevelName(logger_instance.level)
        print(
            f"{logger_name} | own={own_name} | effective={effective_name} | "
            f"propagate={logger_instance.propagate} | handlers={len(logger_instance.handlers)}"
        )
