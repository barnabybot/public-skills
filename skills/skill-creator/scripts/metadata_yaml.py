"""Stdlib-only YAML frontmatter and nested metadata block parser for SKILL.md files."""
from __future__ import annotations

import re
from typing import Any

BLOCK_SCALAR_RE = re.compile(r"^([|>])([1-9])?([+-])?(?:\s+#.*)?$")
KEY_LINE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(.*)$")


def _strip_inline_comment(text: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(text):
        if in_double:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
            continue
        if in_single:
            if ch == "'":
                in_single = False
            continue
        if ch == '"':
            in_double = True
        elif ch == "'":
            in_single = True
        elif ch == "#" and (idx == 0 or text[idx - 1] in (" ", "\t")):
            return text[:idx].rstrip()
    return text.rstrip()


def _parse_double_quoted(raw: str) -> str:
    chars: list[str] = []
    idx = 1
    length = len(raw)
    escapes = {"n": "\n", "r": "\r", "t": "\t", '"': '"', "\\": "\\", "/": "/"}
    while idx < length:
        ch = raw[idx]
        if ch == "\\" and idx + 1 < length:
            nxt = raw[idx + 1]
            chars.append(escapes.get(nxt, nxt))
            idx += 2
            continue
        if ch == '"':
            return "".join(chars)
        chars.append(ch)
        idx += 1
    return "".join(chars)


def _parse_single_quoted(raw: str) -> str:
    chars: list[str] = []
    idx = 1
    length = len(raw)
    while idx < length:
        ch = raw[idx]
        if ch == "'":
            if idx + 1 < length and raw[idx + 1] == "'":
                chars.append("'")
                idx += 2
                continue
            return "".join(chars)
        chars.append(ch)
        idx += 1
    return "".join(chars)


def _parse_scalar(raw: str) -> str | None:
    stripped = raw.strip()
    if not stripped:
        return None
    if stripped.startswith('"'):
        return _parse_double_quoted(stripped)
    if stripped.startswith("'"):
        return _parse_single_quoted(stripped)
    cleaned = _strip_inline_comment(stripped).strip()
    if not cleaned or cleaned in ("null", "Null", "NULL", "~"):
        return None
    return cleaned


def _parse_flow_list(raw: str) -> list[str] | None:
    cleaned = _strip_inline_comment(raw).strip()
    if not (cleaned.startswith("[") and cleaned.endswith("]")):
        return None
    inner = cleaned[1:-1].strip()
    if not inner:
        return []
    items: list[str] = []
    buf: list[str] = []
    in_single = False
    in_double = False
    escaped = False
    for ch in inner:
        if in_double:
            buf.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
            continue
        if in_single:
            buf.append(ch)
            if ch == "'":
                in_single = False
            continue
        if ch == '"':
            in_double = True
            buf.append(ch)
        elif ch == "'":
            in_single = True
            buf.append(ch)
        elif ch == ",":
            parsed = _parse_scalar("".join(buf))
            items.append("" if parsed is None else parsed)
            buf = []
        else:
            buf.append(ch)
    if buf or inner.endswith(","):
        parsed = _parse_scalar("".join(buf))
        items.append("" if parsed is None else parsed)
    return items


def _fold_block_lines(content_lines: list[str], style: str, chomp: str) -> str:
    trailing_blanks = 0
    while content_lines and content_lines[-1] == "":
        trailing_blanks += 1
        content_lines.pop()

    if not content_lines:
        return "\n" * trailing_blanks if chomp == "+" else ""

    if style == "|":
        body = "\n".join(content_lines)
    else:
        parts: list[str] = []
        prev_was_blank = False
        prev_was_indented = False
        for idx, line in enumerate(content_lines):
            if line == "":
                parts.append("\n")
                prev_was_blank = True
                continue
            is_indented = line.startswith((" ", "\t"))
            if idx == 0 or prev_was_blank:
                parts.append(line)
            elif is_indented or prev_was_indented:
                parts.append("\n" + line)
            else:
                parts.append(" " + line)
            prev_was_blank = False
            prev_was_indented = is_indented
        body = "".join(parts)

    if chomp == "-":
        return body
    if chomp == "+":
        return body + "\n" * (trailing_blanks + 1)
    return body + "\n"


def _consume_block_scalar(
    lines: list[str],
    start: int,
    parent_indent: int,
    style: str,
    explicit_indent: str | None,
    chomp: str,
) -> tuple[str, int]:
    idx = start
    raw_block: list[str] = []
    content_indent: int | None = parent_indent + int(explicit_indent) if explicit_indent else None
    while idx < len(lines):
        line = lines[idx]
        if not line.strip():
            raw_block.append("")
            idx += 1
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent <= parent_indent:
            break
        if content_indent is None:
            content_indent = indent
        raw_block.append(line[content_indent:] if len(line) >= content_indent else "")
        idx += 1
    return _fold_block_lines(raw_block, style, chomp), idx


def extract_frontmatter(text: str) -> str | None:
    cleaned = text.lstrip("\ufeff")
    match = re.match(r"\A---[ \t]*\r?\n(.*?)\r?\n(?:---|\.\.\.)[ \t]*(?:\r?\n|\Z)", cleaned, re.DOTALL)
    if match:
        return match.group(1)
    empty_match = re.match(r"\A---[ \t]*\r?\n(?:---|\.\.\.)[ \t]*(?:\r?\n|\Z)", cleaned)
    if empty_match:
        return ""
    return None


def parse_metadata_block(frontmatter: str) -> tuple[bool, dict[str, Any] | None]:
    lines = frontmatter.splitlines()
    meta_idx: int | None = None
    meta_rest = ""
    for idx, line in enumerate(lines):
        if line.startswith((" ", "\t")):
            continue
        match = re.match(r"^metadata:[ \t]*(.*)$", line)
        if match:
            meta_idx = idx
            meta_rest = match.group(1)
            break

    if meta_idx is None:
        return False, None

    stripped_rest = _strip_inline_comment(meta_rest).strip()
    if stripped_rest:
        if stripped_rest == "{}":
            return True, {}
        return True, None

    block_lines: list[str] = []
    for line in lines[meta_idx + 1 :]:
        if not line.strip() or line.lstrip(" ").startswith("#"):
            block_lines.append(line)
            continue
        if not line.startswith((" ", "\t")):
            break
        block_lines.append(line)

    child_indent: int | None = None
    for line in block_lines:
        stripped = line.lstrip(" ")
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith("\t"):
            return True, None
        child_indent = len(line) - len(stripped)
        break

    if child_indent is None:
        return True, {}

    result: dict[str, Any] = {}
    idx = 0
    total = len(block_lines)
    while idx < total:
        line = block_lines[idx]
        stripped = line.lstrip(" ")
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        indent = len(line) - len(stripped)
        if indent != child_indent:
            idx += 1
            continue
        key_match = KEY_LINE_RE.match(stripped)
        if not key_match:
            return True, None
        key = key_match.group(1)
        rest = key_match.group(2).strip()
        idx += 1

        block_match = BLOCK_SCALAR_RE.match(rest)
        if block_match:
            val, idx = _consume_block_scalar(
                block_lines,
                idx,
                child_indent,
                block_match.group(1),
                block_match.group(2),
                block_match.group(3) or "",
            )
            result[key] = val.strip()
            continue

        if rest:
            flow = _parse_flow_list(rest)
            if flow is not None:
                result[key] = flow
                continue
            scalar = _parse_scalar(rest)
            if scalar is not None and not rest.startswith(('"', "'")):
                parts = [scalar]
                while idx < total:
                    nxt = block_lines[idx]
                    nxt_stripped = nxt.lstrip(" ")
                    if not nxt_stripped or nxt_stripped.startswith("#"):
                        break
                    nxt_indent = len(nxt) - len(nxt_stripped)
                    if nxt_indent <= child_indent or nxt_stripped.startswith("- "):
                        break
                    parts.append(_strip_inline_comment(nxt_stripped).strip())
                    idx += 1
                result[key] = " ".join(part for part in parts if part)
            else:
                result[key] = scalar
            continue

        list_items: list[str] = []
        nested_map: dict[str, Any] = {}
        saw_list = False
        saw_nested = False
        while idx < total:
            nxt = block_lines[idx]
            nxt_stripped = nxt.lstrip(" ")
            if not nxt_stripped or nxt_stripped.startswith("#"):
                idx += 1
                continue
            nxt_indent = len(nxt) - len(nxt_stripped)
            if nxt_indent < child_indent:
                break
            if nxt_indent == child_indent and not (nxt_stripped == "-" or nxt_stripped.startswith("- ")):
                break
            if nxt_stripped == "-" or nxt_stripped.startswith("- "):
                saw_list = True
                item_raw = nxt_stripped[1:].strip()
                item_block = BLOCK_SCALAR_RE.match(item_raw)
                if item_block:
                    item_val, idx = _consume_block_scalar(
                        block_lines,
                        idx + 1,
                        nxt_indent,
                        item_block.group(1),
                        item_block.group(2),
                        item_block.group(3) or "",
                    )
                    list_items.append(item_val.strip())
                else:
                    parsed_item = _parse_scalar(item_raw)
                    list_items.append("" if parsed_item is None else parsed_item)
                    idx += 1
                continue
            nested_key = KEY_LINE_RE.match(nxt_stripped)
            if nested_key and nxt_indent > child_indent:
                saw_nested = True
                nested_map[nested_key.group(1)] = _parse_scalar(nested_key.group(2))
                idx += 1
                continue
            break

        if saw_list:
            result[key] = list_items
        elif saw_nested:
            result[key] = nested_map
        else:
            result[key] = None

    return True, result
