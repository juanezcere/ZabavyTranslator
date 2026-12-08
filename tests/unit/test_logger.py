import logging

from zabavytranslator.logger import (
    APP_LOGGER_NAME,
    configure_logging,
    resolve_log_dir,
    resolve_log_level,
)


def _reset_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    logger.setLevel(logging.NOTSET)
    logger.propagate = True
    return logger


def test_resolve_log_level_accepts_name_and_number():
    assert resolve_log_level("INFO") == logging.INFO
    assert resolve_log_level("debug") == logging.DEBUG
    assert resolve_log_level("20") == logging.INFO
    assert resolve_log_level(10) == logging.DEBUG


def test_resolve_log_level_uses_env_and_default(monkeypatch):
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    assert resolve_log_level(None) == logging.INFO
    monkeypatch.setenv("LOG_LEVEL", "WARNING")
    assert resolve_log_level(None) == logging.WARNING
    monkeypatch.setenv("LOG_LEVEL", "not-a-level")
    assert resolve_log_level(None) == logging.INFO


def test_resolve_log_dir_uses_env(monkeypatch, tmp_path):
    monkeypatch.setenv("ZABAVY_LOG_DIR", str(tmp_path / "logs"))
    assert resolve_log_dir() == (tmp_path / "logs")


def test_configure_logging_creates_handlers_and_file(tmp_path):
    logger = _reset_logger("zabavytranslator.test")
    configured = configure_logging("zabavytranslator.test", tmp_path, "INFO")

    assert configured is logger
    assert logger.level == logging.INFO
    assert logger.propagate is False
    assert (
        len(
            [
                h
                for h in logger.handlers
                if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
            ]
        )
        == 1
    )
    file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
    assert len(file_handlers) == 1
    log_file = tmp_path / file_handlers[0].baseFilename.split("/")[-1]
    assert log_file.exists()
    assert log_file.name.startswith("zabavytranslator.test_")


def test_configure_logging_is_idempotent_for_handlers(tmp_path):
    logger = _reset_logger("zabavytranslator.test2")
    configure_logging("zabavytranslator.test2", tmp_path, "INFO")
    configure_logging("zabavytranslator.test2", tmp_path, "DEBUG")

    stream_handlers = [
        h
        for h in logger.handlers
        if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
    ]
    file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
    assert len(stream_handlers) == 1
    assert len(file_handlers) == 1
    assert logger.level == logging.DEBUG
    assert all(h.level == logging.DEBUG for h in logger.handlers)


def test_configure_logging_uses_canonical_root_name(tmp_path):
    _reset_logger(APP_LOGGER_NAME)
    configured = configure_logging(APP_LOGGER_NAME, tmp_path, "INFO")
    child = logging.getLogger(f"{APP_LOGGER_NAME}.cli")
    assert configured.name == APP_LOGGER_NAME
    assert child.parent is configured
