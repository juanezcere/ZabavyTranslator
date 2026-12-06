import logging
import sys


APP_LOGGER_NAME: str = "zabavytranslator"

CLI_LOGGER_NAME: str = f"{APP_LOGGER_NAME}.cli"
API_LOGGER_NAME: str = f"{APP_LOGGER_NAME}.api"
GUI_LOGGER_NAME: str = f"{APP_LOGGER_NAME}.gui"


def configure_logging(logger: logging.Logger, log_level: int = logging.INFO) -> logging.Logger:
    logger.setLevel(log_level)
    logger.propagate = False
    if not logger.handlers:
        stderr_handler: logging.StreamHandler = logging.StreamHandler(
            stream=sys.stderr)
        log_formatter: logging.Formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        stderr_handler.setFormatter(log_formatter)
        logger.addHandler(stderr_handler)
    logger.setLevel(log_level)
    return logger