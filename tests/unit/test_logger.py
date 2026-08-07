"""Unit tests for infrastructure/logging/logger_config.py (TK-008)."""

import glob
import logging
import os
from pathlib import Path

import pytest

from zabavytranslator.infrastructure.logging.logger_config import configure_logging


@pytest.fixture()
def isolated_log_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    log_dir = tmp_path / "logs"
    monkeypatch.setenv("ZABAVY_LOG_DIR", str(log_dir))
    return log_dir


class TestConfigureLogging:
    def test_installs_stream_and_file_handlers(
        self, isolated_log_dir: Path
    ) -> None:
        configure_logging()
        handlers = logging.getLogger().handlers
        assert len(handlers) == 2
        assert {type(h) for h in handlers} == {
            logging.StreamHandler,
            logging.FileHandler,
        }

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
        self,
        capsys: pytest.CaptureFixture[str],
        isolated_log_dir: Path,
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

    def test_below_level_not_emitted(
        self,
        capsys: pytest.CaptureFixture[str],
        isolated_log_dir: Path,
    ) -> None:
        configure_logging(logging.WARNING)
        logger = logging.getLogger("zabavytranslator.core")
        logger.info("should not appear")
        logger.error("an error")
        err = capsys.readouterr().err
        assert "should not appear" not in err
        assert "[ERROR][zabavytranslator.core] an error" in err


class TestFileLogging:
    def test_creates_per_execution_log_file(
        self, isolated_log_dir: Path
    ) -> None:
        configure_logging()
        files = glob.glob(str(isolated_log_dir / "zabavytranslator_*.log"))
        assert len(files) == 1

    def test_log_file_matches_name_pattern(
        self, isolated_log_dir: Path
    ) -> None:
        configure_logging(logging.INFO)
        files = glob.glob(str(isolated_log_dir / "zabavytranslator_*.log"))
        assert files, "no log file created"
        assert Path(files[0]).parent == isolated_log_dir

    def test_actual_events_are_written_to_file(
        self, isolated_log_dir: Path
    ) -> None:
        configure_logging(logging.DEBUG)
        logger = logging.getLogger("zabavytranslator.services")
        logger.info("hello file")
        files = glob.glob(str(isolated_log_dir / "zabavytranslator_*.log"))
        assert len(files) == 1
        content = Path(files[0]).read_text(encoding="utf-8")
        assert "[INFO][zabavytranslator.services] hello file" in content