import json
import re
from pathlib import Path

from zabavytranslator.core.enums import LanguageType
from zabavytranslator.core.models import FileTranslationJob
from zabavytranslator.core.ports import ICommand

SUPPORTED_FILE_EXTENSIONS = {".txt", ".md", ".json"}
MAX_CHUNK_CHARS = 1000


class ReadFileCommand(ICommand):
    def __init__(self, job: FileTranslationJob):
        self.job = job

    def execute(self) -> None:
        path = self.job.source_path
        suffix = path.suffix.lower()
        if suffix not in SUPPORTED_FILE_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type '{suffix or '(none)'}'. Supported: .txt, .md, .json"
            )
        self.job.original_content = path.read_text(encoding="utf-8")


class WriteFileCommand(ICommand):
    def __init__(self, job: FileTranslationJob):
        self.job = job

    def execute(self) -> None:
        self.job.output_dir.mkdir(parents=True, exist_ok=True)
        for target in self.job.targets:
            content = self.job.results.get(target, "")
            output_path = build_output_path(self.job.source_path, self.job.output_dir, target)
            output_path.write_text(content, encoding="utf-8")


def build_output_path(source_path: Path, output_dir: Path, target: LanguageType) -> Path:
    return output_dir / f"{source_path.stem}.{target.value}{source_path.suffix}"


def _is_translatable_text(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return False
    return any(ch.isalpha() for ch in stripped)


def _translate_text_preserving_whitespace(text: str, translate_func) -> str:
    if not _is_translatable_text(text):
        return text
    leading = len(text) - len(text.lstrip(" \t"))
    trailing_len = len(text) - len(text.rstrip(" \t"))
    core = text[leading : len(text) - trailing_len] if trailing_len else text[leading:]
    if not core.strip():
        return text
    translated = translate_func(core)
    return text[:leading] + translated + (text[len(text) - trailing_len :] if trailing_len else "")


def _split_long_text(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    pieces: list[str] = []
    remaining = text
    while len(remaining) > max_chars:
        window = remaining[:max_chars]
        split_at = max_chars
        for sep in [". ", "! ", "? ", "; ", ": ", ", ", " "]:
            idx = window.rfind(sep)
            if idx > max_chars // 3:
                split_at = idx + len(sep)
                break
        pieces.append(remaining[:split_at])
        remaining = remaining[split_at:]
    if remaining:
        pieces.append(remaining)
    return pieces


def _translate_chunk_text(text: str, translate_func, max_chars: int = MAX_CHUNK_CHARS) -> str:
    if not _is_translatable_text(text):
        return text
    if len(text) <= max_chars:
        return _translate_text_preserving_whitespace(text, translate_func)
    parts = _split_long_text(text, max_chars=max_chars)
    translated_parts: list[str] = []
    for part in parts:
        if _is_translatable_text(part):
            translated_parts.append(_translate_text_preserving_whitespace(part, translate_func))
        else:
            translated_parts.append(part)
    return "".join(translated_parts)


def split_text_chunks(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    # Kept for tests/utility; preserves separators.
    if not text:
        return []
    parts = re.split(r"(\n\s*\n+)", text)
    chunks: list[str] = []
    current = ""
    for part in parts:
        if not part:
            continue
        if not current:
            current = part
            continue
        if len(current) + len(part) <= max_chars:
            current += part
        else:
            chunks.extend(_split_long_text(current, max_chars))
            current = part
    if current:
        chunks.extend(_split_long_text(current, max_chars))
    return chunks or [text]


def translate_plain_text(text: str, translate_func, max_chars: int = MAX_CHUNK_CHARS) -> str:
    if not _is_translatable_text(text):
        return text
    lines = re.split(r"(\r?\n)", text)
    out: list[str] = []
    buffer = ""
    for part in lines:
        if part in ("\n", "\r\n"):
            if buffer:
                out.append(_translate_chunk_text(buffer, translate_func, max_chars=max_chars))
                buffer = ""
            out.append(part)
            continue
        # line content
        if buffer:
            buffer += part
        else:
            buffer = part
        # flush by paragraph boundaries handled by blank lines; keep single lines as units
        out.append(_translate_chunk_text(buffer, translate_func, max_chars=max_chars))
        buffer = ""
    if buffer:
        out.append(_translate_chunk_text(buffer, translate_func, max_chars=max_chars))
    return "".join(out)


_MD_FENCE_RE = re.compile(r"(```[\s\S]*?```|~~~[\s\S]*?~~~)", re.MULTILINE)
_MD_INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1", re.DOTALL)
_MD_PREFIX_RE = re.compile(r"^(\s*(?:#{1,6}\s+|>\s+|(?:[-*+]|\d+\.)\s+|\|\s*))")


def translate_markdown_text(
    text: str, translate_func, override: bool, max_chars: int = MAX_CHUNK_CHARS
) -> str:
    if override:
        return translate_plain_text(text, translate_func, max_chars=max_chars)

    parts: list[str] = []
    last = 0
    for match in _MD_FENCE_RE.finditer(text):
        before = text[last : match.start()]
        if before:
            parts.append(_translate_markdown_segment(before, translate_func, max_chars=max_chars))
        parts.append(match.group(0))
        last = match.end()
    tail = text[last:]
    if tail:
        parts.append(_translate_markdown_segment(tail, translate_func, max_chars=max_chars))
    return (
        "".join(parts)
        if parts
        else _translate_markdown_segment(text, translate_func, max_chars=max_chars)
    )


def _translate_markdown_segment(text: str, translate_func, max_chars: int) -> str:
    lines = re.split(r"(\r?\n)", text)
    out: list[str] = []
    for part in lines:
        if part in ("\n", "\r\n"):
            out.append(part)
            continue
        out.append(_translate_markdown_line(part, translate_func, max_chars=max_chars))
    return "".join(out)


def _translate_markdown_line(line: str, translate_func, max_chars: int) -> str:
    if not _is_translatable_text(line):
        return line

    prefix_match = _MD_PREFIX_RE.match(line)
    prefix = prefix_match.group(1) if prefix_match else ""
    content = line[len(prefix) :]
    if not content.strip():
        return line

    # Preserve inline code spans within content.
    chunks: list[str] = []
    last = 0
    for match in _MD_INLINE_CODE_RE.finditer(content):
        before = content[last : match.start()]
        if before:
            chunks.append(_translate_chunk_text(before, translate_func, max_chars=max_chars))
        chunks.append(match.group(0))
        last = match.end()
    tail = content[last:]
    if tail:
        chunks.append(_translate_chunk_text(tail, translate_func, max_chars=max_chars))
    if not chunks:
        translated_content = _translate_chunk_text(content, translate_func, max_chars=max_chars)
    else:
        translated_content = "".join(chunks)
    return prefix + translated_content


def translate_json_text(
    text: str, translate_func, override: bool, max_chars: int = MAX_CHUNK_CHARS
) -> str:
    data = json.loads(text)
    translated = _translate_json_value(data, translate_func, override, max_chars=max_chars)
    return json.dumps(translated, ensure_ascii=False, indent=2) + "\n"


def _translate_json_value(value, translate_func, override: bool, max_chars: int):
    if isinstance(value, str):
        return (
            _translate_chunk_text(value, translate_func, max_chars=max_chars)
            if _is_translatable_text(value)
            else value
        )
    if isinstance(value, list):
        return [
            _translate_json_value(item, translate_func, override, max_chars=max_chars)
            for item in value
        ]
    if isinstance(value, dict):
        result: dict[str, object] = {}
        for key, item in value.items():
            new_key = (
                _translate_chunk_text(key, translate_func, max_chars=max_chars)
                if override and _is_translatable_text(key)
                else key
            )
            result[new_key] = _translate_json_value(
                item, translate_func, override, max_chars=max_chars
            )
        return result
    return value


def translate_file_content(content: str, suffix: str, translate_func, override: bool) -> str:
    ext = suffix.lower()
    if ext == ".txt":
        return translate_plain_text(content, translate_func)
    if ext == ".md":
        return translate_markdown_text(content, translate_func, override=override)
    if ext == ".json":
        return translate_json_text(content, translate_func, override=override)
    raise ValueError(f"Unsupported file type '{ext or '(none)'}'. Supported: .txt, .md, .json")
