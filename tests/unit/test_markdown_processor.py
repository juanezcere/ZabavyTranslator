"""Tests for markdown_processor.py (TK-012)."""

import pytest

from zabavytranslator.core.types import Language
from zabavytranslator.infrastructure.processors.markdown_processor import (
    MarkdownProcessor,
)

SRC = """# Title

Hello **world** and [link](https://example.com).

```python
print("keep")
```

| A | B |
|---|---|
| 1 | 2 |

![img](img.png)

* item
"""

IDENTITY = [
    "Title",
    "Hello ",
    "world",
    " and ",
    "link",
    ".",
    "item",
]

TRANSLATED = ["Titulo", "Hola ", "mundo", " y ", "enlace", ".", "elemento"]


def p() -> MarkdownProcessor:
    return MarkdownProcessor()


class TestExtractTranslatable:
    def test_extracts_only_plain_text(self) -> None:
        assert p().extract_translatable(SRC) == IDENTITY

    def test_excludes_code_block_content(self) -> None:
        nodes = p().extract_translatable('```python\nprint("x")\n```')
        assert not any('print("x")' in node for node in nodes)

    def test_table_content_not_extracted(self) -> None:
        nodes = " ".join(p().extract_translatable(SRC))
        assert "|" not in nodes
        assert " A " not in nodes

    def test_image_alt_not_extracted(self) -> None:
        assert p().extract_translatable("![img](img.png)") == []

    def test_empty_document(self) -> None:
        assert p().extract_translatable("") == []


class TestRebuild:
    def test_translates_plain_text(self) -> None:
        out = p().rebuild(SRC, TRANSLATED, Language.ENGLISH, Language.SPANISH)
        assert "# Titulo" in out
        assert "Hola **mundo** y [enlace]" in out

    def test_code_block_preserved_verbatim(self) -> None:
        out = p().rebuild(SRC, TRANSLATED, Language.ENGLISH, Language.SPANISH)
        assert 'print("keep")' in out

    def test_link_url_preserved(self) -> None:
        out = p().rebuild(SRC, TRANSLATED, Language.ENGLISH, Language.SPANISH)
        assert "https://example.com" in out
        assert "[enlace](https://example.com)" in out

    def test_table_preserved(self) -> None:
        out = p().rebuild(SRC, TRANSLATED, Language.ENGLISH, Language.SPANISH)
        assert "| A | B |" in out
        assert "| 1 | 2 |" in out

    def test_image_preserved(self) -> None:
        out = p().rebuild(SRC, TRANSLATED, Language.ENGLISH, Language.SPANISH)
        assert "![img](img.png)" in out

    def test_identity_translation_is_lossless(self) -> None:
        out = p().rebuild(SRC, p().extract_translatable(SRC), Language.ENGLISH, Language.SPANISH)
        assert out == SRC

    def test_mismatched_node_count_raises(self) -> None:
        with pytest.raises(ValueError, match="count must match"):
            p().rebuild(SRC, ["too", "few"], Language.ENGLISH, Language.SPANISH)