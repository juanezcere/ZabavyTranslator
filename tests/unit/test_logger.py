import logging

from zabavytranslator.logger import (
    DEFAULT_LOG_LEVEL,
    add_console_handler,
    add_file_handler,
    configure_logging,
    get_instance_id,
    list_loggers,
    set_loggers_level,
)


def _reset_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    logger.setLevel(logging.NOTSET)
    logger.propagate = True
    return logger


def test_get_instance_id_has_expected_parts():
    instance_id = get_instance_id()
    parts = instance_id.split("-")
    assert len(parts) >= 3
    assert parts[1].isdigit()
    assert len(parts[2]) == 6


def test_add_console_handler_returns_stream_handler():
    handler = add_console_handler()
    assert isinstance(handler, logging.StreamHandler)
    assert not isinstance(handler, logging.FileHandler)
    handler.close()


def test_add_file_handler_writes_file(tmp_path):
    log_file = tmp_path / "app.log"
    handler = add_file_handler(log_file)
    logger = logging.getLogger("zabavytranslator.test.file_handler")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    logger.info("hello")
    handler.close()
    logger.removeHandler(handler)

    assert log_file.exists()
    assert "hello" in log_file.read_text(encoding="utf-8")


def test_configure_logging_creates_handlers_and_file(tmp_path):
    logger = _reset_logger("zabavytranslator.test.configure")
    configured = configure_logging(
        "zabavytranslator.test.configure", level=logging.INFO, path=tmp_path
    )

    assert configured is logger
    assert logger.level == logging.INFO
    stream_handlers = [
        h
        for h in logger.handlers
        if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
    ]
    file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
    assert len(stream_handlers) == 1
    assert len(file_handlers) == 1
    assert file_handlers[0].baseFilename.startswith(str(tmp_path))


def test_list_loggers_filters_by_keyword():
    _reset_logger("zabavytranslator.test.listing.alpha")
    _reset_logger("zabavytranslator.test.listing.beta")
    result = list_loggers("listing.alpha")
    assert "zabavytranslator.test.listing.alpha" in result
    assert "zabavytranslator.test.listing.beta" not in result


def test_set_loggers_level_updates_loggers():
    logger = _reset_logger("zabavytranslator.test.setlevel")
    logger.setLevel(logging.WARNING)
    set_loggers_level(logging.DEBUG)
    assert logging.getLogger().level == logging.DEBUG
    assert logging.getLogger("zabavytranslator.test.setlevel").level == logging.DEBUG
    set_loggers_level(DEFAULT_LOG_LEVEL)
