"""Unit tests for infrastructure/logging/logger_config.py (TK-008)."""

import logging
import os

import pytest

from zabavytranslator.infrastructure.logging.logger_config import configure_logging


class TestConfigureLogging:
    def test_install_a_stream_handler(self) -> None:
        configure_logging()
        handlers = logging.getLogger().handlers
        assert len(handlers) == 1
        assert isinstance(handlers[0], logging.StreamHandler)

    def test_default_level_is_info(self) -> None:
        configure_logging()
        assert logging.getLogger().level == logging.INFO

    def test_level_from_environment(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        configure_logging()
        assert logging.getLogger().level == logging.DEBUG

    def test_invalid_env_falls_back_to_info(self, caplog: pytest.LogCaptureFixture) -> None:
        old = os.getenv("LOG_LEVEL")
        os.environ["LOG_LEVEL"] = "NONSENSE"
        try:
            configure_logging()
        finally:
            if old is None:
                os.environ.pop("LOG_LEVEL", None)
            else:
                os.environ["LOG_LEVEL"] = old
        assert logging.getLogger().level == logging.INFO

    def test_explicit_level_parameter(self) -> None:
        configure_logging(logging.ERROR)
        assert logging.getLogger().level == logging.ERROR


class TestLogCapAndFormat:
    def test_levels_and_format(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        configure_logging(logging.DEBUG)
        logger = logging.getLogger("zabavytranslator.core")
        logger.info("starting")
        logger.warning("a warning")
        logger.error("an error")

        err = capsys.readouterr().err
        assert "[INFO][zabavytranslator.core] starting" in err
        assert "[WARNING][zabavytranslator.core] a warning" in err
        assert "[ERROR][zabavytranslator.core] an error" in err

    def test_below_level_not_emitted(self, capsys: pytest.CaptureFixture[str]) -> None:
        configure_logging(logging.WARNING)
        logger = logging.getLogger("zabavytranslator.core")
        logger.info("should not appear")
        logger.error("an error")
        err = capsys.readouterr().err
        assert "should not appear" not in err
        assert "[ERROR][zabavytranslator.core] an error" in err