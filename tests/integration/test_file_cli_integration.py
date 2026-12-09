from zabavytranslator.core.models import App
from zabavytranslator.presentation.cli import build_cli_parser, parse_args


def test_cli_file_translation_end_to_end(monkeypatch, tmp_path, capsys):
    source = tmp_path / "note.md"
    source.write_text("# Hello\n\nThis is text.\n\n```py\nprint('x')\n```\n", encoding="utf-8")
    output = tmp_path / "out"

    def fake_translate_text(self, text):
        return f"[[{self.target.value}]]{text.strip()}"

    monkeypatch.setattr(
        "zabavytranslator.infrastructure.translator.TextTranslatorCommand.translate_text",
        fake_translate_text,
    )

    app = App(name="zabavytranslator", title="Zabavy Translator")
    parser = build_cli_parser(app)
    exit_code = parse_args(
        app, parser, ["-f", str(source), "-l", "es,fr", "-o", str(output), "-s", "en"]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "[es]" in captured.out
    assert (output / "note.es.md").exists()
    assert (output / "note.fr.md").exists()
    es_content = (output / "note.es.md").read_text(encoding="utf-8")
    assert "```py\nprint('x')\n```" in es_content
