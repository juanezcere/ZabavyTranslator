"""Unit tests for the CLI entry point (TK-015)."""

from pathlib import Path

import pytest

from zabavytranslator.main import build_parser, main


class TestParser:
    def test_parser_requires_input_and_target(self) -> None:
        parser = build_parser()
        with pytest.raises(SystemExit):
            parser.parse_args([])

    def test_parser_accepts_multiple_targets(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["doc.md", "-t", "es", "-t", "fr"])
        assert args.input == Path("doc.md")
        assert args.targets == ["es", "fr"]

    def test_parser_default_source_is_auto(self) -> None:
        args = build_parser().parse_args(["doc.md", "-t", "es"])
        assert args.source == "auto"

    def test_parser_default_output_dir_is_none(self) -> None:
        args = build_parser().parse_args(["doc.md", "-t", "es"])
        assert args.output_dir is None

    def test_parser_accepts_output_dir(self) -> None:
        args = build_parser().parse_args(["doc.md", "-t", "es", "-o", "out"])
        assert args.output_dir == Path("out")


class TestMain:
    def test_main_rejects_invalid_source_language(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc:
            main(["doc.md", "-t", "es", "-s", "zz"])
        assert exc.value.code == 2
        assert "Unsupported language code" in capsys.readouterr().err

    def test_main_rejects_invalid_target_language(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc:
            main(["doc.md", "-t", "xx"])
        assert exc.value.code == 2

    def test_main_rejects_missing_file(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc:
            main([str(tmp_path / "nope.md"), "-t", "es"])
        assert exc.value.code == 2
        assert "not found" in capsys.readouterr().err