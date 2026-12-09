import json

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import FileTranslationJob
from zabavytranslator.infrastructure.files import (
    ReadFileCommand,
    WriteFileCommand,
    build_output_path,
    split_text_chunks,
    translate_file_content,
    translate_markdown_text,
    translate_plain_text,
)


def upper(text: str) -> str:
    return text.upper()


def test_read_file_command_reads_content(tmp_path):
    source = tmp_path / "note.txt"
    source.write_text("hello", encoding="utf-8")
    job = FileTranslationJob(
        source_path=source,
        output_dir=tmp_path / "out",
        source_language=LanguageType.English,
        targets=[LanguageType.Spanish],
    )

    ReadFileCommand(job).execute()

    assert job.original_content == "hello"


def test_write_file_command_writes_per_target(tmp_path):
    source = tmp_path / "note.txt"
    job = FileTranslationJob(
        source_path=source,
        output_dir=tmp_path / "out",
        source_language=LanguageType.English,
        targets=[LanguageType.Spanish, LanguageType.French],
        results={LanguageType.Spanish: "hola", LanguageType.French: "bonjour"},
    )

    WriteFileCommand(job).execute()

    assert (tmp_path / "out" / "note.es.txt").read_text(encoding="utf-8") == "hola"
    assert (tmp_path / "out" / "note.fr.txt").read_text(encoding="utf-8") == "bonjour"


def test_build_output_path_uses_language_suffix(tmp_path):
    path = build_output_path(tmp_path / "doc.md", tmp_path / "out", LanguageType.Spanish)
    assert path == tmp_path / "out" / "doc.es.md"


def test_read_file_command_rejects_unsupported_extension(tmp_path):
    source = tmp_path / "note.pdf"
    source.write_text("hello", encoding="utf-8")
    job = FileTranslationJob(
        source_path=source,
        output_dir=tmp_path / "out",
        source_language=LanguageType.English,
        targets=[LanguageType.Spanish],
    )
    try:
        ReadFileCommand(job).execute()
    except ValueError as err:
        assert "Unsupported file type" in str(err)
    else:
        raise AssertionError("Expected ValueError")


def test_split_text_chunks_by_paragraphs():
    text = "Para one.\n\nPara two.\n\nPara three."
    chunks = split_text_chunks(text, max_chars=20)
    assert len(chunks) >= 2
    assert "".join(chunks) == text


def test_translate_plain_text_preserves_newlines():
    text = "Hello\n\nWorld\n"
    result = translate_plain_text(text, upper, max_chars=100)
    assert result == "HELLO\n\nWORLD\n"


def test_translate_markdown_preserves_code_by_default():
    md = "# Title\n\nText here.\n\n```py\nprint('hi')\n```\n\nUse `code` inline.\n"
    result = translate_markdown_text(md, upper, override=False, max_chars=100)

    assert result.startswith("# TITLE")
    assert "TEXT HERE." in result
    assert "```py\nprint('hi')\n```" in result
    assert "`code`" in result
    assert "\n\n```py" in result
    assert result.endswith("\n")


def test_translate_markdown_override_translates_code():
    md = "```txt\nhello\n```\n\n`world`\n"
    result = translate_markdown_text(md, upper, override=True, max_chars=100)

    assert "HELLO" in result
    assert "WORLD" in result


def test_translate_json_preserves_keys_by_default():
    content = json.dumps({"title": "Hello", "meta": {"note": "World", "count": 1}})
    result = translate_file_content(content, ".json", upper, override=False)
    data = json.loads(result)

    assert data["title"] == "HELLO"
    assert data["meta"]["note"] == "WORLD"
    assert data["meta"]["count"] == 1


def test_translate_json_override_translates_keys():
    content = json.dumps({"title": "Hello", "nested": {"name": "World"}})
    result = translate_file_content(content, ".json", upper, override=True)
    data = json.loads(result)

    assert data["TITLE"] == "HELLO"
    assert data["NESTED"]["NAME"] == "WORLD"
