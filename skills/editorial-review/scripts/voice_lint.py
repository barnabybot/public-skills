#!/usr/bin/env python3
"""Lexical and style backstop for Lens E and STE prose.

    python3 skills/editorial-review/scripts/voice_lint.py PATH
        [--surface analytical|professional|note|essay]
        [--strict-style | --ste]
        [--json]

Checks banned vocabulary, banned phrases, unspaced em dashes, negation-contrast
constructions, announcing-pair subheads, superficial participle tails, copula
avoidance, filler phrases, faux-British hedging adverbs (`rather`), sycophancy,
vague attribution, self-commentary, and US spellings.

On analytical, professional, and note, a file over 300 words with no level-two
heading triggers rule unsectioned. Essay skips that rule.

With --strict-style (alias --ste), also flags inline colons not introducing a
list/blockquote/code block, sentences over 25 words, paragraphs over 6
sentences, ellipses, rhetorical questions, and 5+ digit integers missing
thousands commas. Spaced em dashes are allowed; unspaced em dashes remain
flagged in all modes.

Exit 0 when clean, 1 when problems are found, 2 on a bad invocation.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

SURFACES = ("analytical", "professional", "note", "essay")
SECTION_SURFACES = frozenset({"analytical", "professional", "note"})
SECTION_WORD_LIMIT = 300
STE_MAX_SENTENCE_WORDS = 25
STE_MAX_PARAGRAPH_SENTENCES = 6
TEXT_SUFFIXES = {".md", ".markdown", ".txt", ".text"}

BANNED_WORDS = """
delve delves delved delving
landscape landscapes
leverage leverages leveraged leveraging
tapestry tapestries
weave weaves weaving woven
navigate navigates navigated navigating
robust
comprehensive
multifaceted
underscore underscores underscored underscoring
nuanced
pivotal
paramount
foster fosters fostered fostering
realm realms
harness harnesses harnessed harnessing
seamlessly
crucial
furthermore
moreover
additionally
fundamental
significant
showcase showcases showcased showcasing
intricate
vibrant
interplay
""".split()

BANNED_PHRASES = (
    "here's the kicker",
    "here's the thing",
    "plot twist",
    "let me break this down",
    "the bottom line",
    "make no mistake",
    "can't stress this enough",
    "in today's fast-paced world",
    "in the realm of",
    "it is important to note",
    "it could be argued",
)

FILLER_PHRASES = (
    "in order to",
    "due to the fact that",
    "at this point in time",
    "in the event that",
    "has the ability to",
    "for the purpose of",
    "it should be remembered that",
    "it goes without saying that",
    "in light of the fact that",
    "a large number of",
    "the majority of",
    "with respect to",
    "in terms of",
    "prior to",
    "utilise",
    "utilises",
    "utilised",
    "utilising",
)

SYCOPHANCY_PHRASES = (
    "great question",
    "you're absolutely right",
    "excellent point",
    "i hope this helps",
    "let me know if you'd like",
    "would you like me to",
    "as of my last update",
    "based on available information",
    "the future looks bright",
    "exciting times lie ahead",
    "watch this space",
)

VAGUE_ATTRIBUTIONS = (
    "industry reports suggest",
    "observers have cited",
    "some critics argue",
    "several sources indicate",
    "some experts say",
)

SELF_COMMENTARY_PHRASES = (
    "the chart shows",
    "this section shows",
    "as discussed above",
    "we turn now to",
    "worth noting",
    "the key point is",
    "what stands out here is",
)

BANNED_VOCAB = re.compile(
    r"\b(?:" + "|".join(re.escape(w) for w in sorted(BANNED_WORDS, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)
BANNED_PHRASE = re.compile(
    "|".join(re.escape(p) for p in sorted(BANNED_PHRASES, key=len, reverse=True)),
    re.IGNORECASE,
)
FILLER_PHRASE = re.compile(
    r"\b(?:" + "|".join(re.escape(p) for p in sorted(FILLER_PHRASES, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)
SYCOPHANCY = re.compile(
    "|".join(re.escape(p) for p in sorted(SYCOPHANCY_PHRASES, key=len, reverse=True)),
    re.IGNORECASE,
)
VAGUE_ATTRIBUTION = re.compile(
    "|".join(re.escape(p) for p in sorted(VAGUE_ATTRIBUTIONS, key=len, reverse=True)),
    re.IGNORECASE,
)
SELF_COMMENTARY = re.compile(
    "|".join(re.escape(p) for p in sorted(SELF_COMMENTARY_PHRASES, key=len, reverse=True)),
    re.IGNORECASE,
)
EM_DASH = re.compile("\\S\u2014|\u2014\\S")
COMMA_NOT = re.compile(r"[A-Za-z], not [A-Za-z]")
IS_NOT_TWIN = re.compile(
    r"is not [^\n]{1,40}\.\s+(?:It|That|They) (?:is|are)",
    re.IGNORECASE,
)
ITS_NOT_ITS = re.compile(
    r"\b(?:it's|it is|that's|that is)\s+not\s+(?:just\s+)?[^,.\n]{1,60},\s+(?:it's|it is|that's|that is)\b",
    re.IGNORECASE,
)
SEMICOLON_NOT = re.compile(
    r"\bnot\s+[^;\n]{1,50};\s+(?:it|they|this|that)\s+(?:is|are)\b",
    re.IGNORECASE,
)
FRAGMENT_NEGATION = re.compile(
    r"\bNot\s+[^.!\n]{1,40}\.\s+Not\s+[^.!\n]{1,40}\.\s+But\b"
)
SUPERFICIAL_ING = re.compile(
    r",\s+(?:highlighting|underscoring|emphasising|emphasizing|reflecting|"
    r"contributing to|fostering|showcasing|cultivating|encompassing)\b",
    re.IGNORECASE,
)
COPULA_AVOIDANCE = re.compile(
    r"\b(?:serves as|stands as|boasts a)\b",
    re.IGNORECASE,
)
HEDGING_ADVERB = re.compile(
    r"\brather\b(?!\s+than\b)",
    re.IGNORECASE,
)
ANNOUNCING = re.compile(r"^\*\*[^*]+\.\s+(?:Then|Or|So|But|And)\s")
US_SPELLING = re.compile(
    r"\b(?:"
    r"organiz(?:e|es|ed|ing|er|ation|ations|ational)|"
    r"analyz(?:e|es|ed|ing|er)|"
    r"behaviors?|behavioral|behaviorally|"
    r"utiliz(?:e|es|ed|ing|ation)|"
    r"emphasiz(?:e|es|ed|ing)|"
    r"realiz(?:e|es|ed|ing|ation)|"
    r"prioritiz(?:e|es|ed|ing|ation)|"
    r"optimiz(?:e|es|ed|ing|ation)|"
    r"summariz(?:e|es|ed|ing)|"
    r"categoriz(?:e|es|ed|ing)|"
    r"standardiz(?:e|es|ed|ing)|"
    r"normaliz(?:e|es|ed|ing)|"
    r"moderniz(?:e|es|ed|ing)|"
    r"finaliz(?:e|es|ed|ing)|"
    r"minimiz(?:e|es|ed|ing)|"
    r"maximiz(?:e|es|ed|ing)|"
    r"colors?|colored|coloring|"
    r"favors?|favored|favoring|favorable|"
    r"honors?|honored|honoring|honorable|"
    r"labors?|labored|laboring|"
    r"neighbors?|neighboring|neighborhoods?|"
    r"centers?|centered|centering|"
    r"modeling|canceled|traveled|traveling|labeled|labeling|"
    r"defense|offense"
    r")\b",
    re.IGNORECASE,
)
WORD = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?")
LEVEL_TWO = re.compile(r"^##\s+\S")
URL_RE = re.compile(r"https?://\S+")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
TIME_OR_RATIO_RE = re.compile(r"\b\d+:\d+\b")
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
BARE_FIVE_DIGIT_RE = re.compile(r"(?<![A-Za-z0-9.,/#-])\d{5,}(?![A-Za-z0-9,])")
ELLIPSIS_RE = re.compile(r"\.\.\.|\u2026")
SOURCE_LINE_RE = re.compile(r"^\s*\*?Source:", re.IGNORECASE)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
GENERIC_HEADING_LABELS = frozenset(
    {
        "background",
        "overview",
        "analysis",
        "introduction",
        "conclusion",
        "summary",
        "findings",
        "trends",
        "details",
        "discussion",
        "looking ahead",
    }
)


@dataclass(frozen=True, order=True)
class Finding:
    file: str
    line: int
    rule: str
    text: str

    def as_dict(self) -> dict:
        return {"file": self.file, "line": self.line, "rule": self.rule, "text": self.text}


def normalise_quotes(text: str) -> str:
    return text.replace("\u2019", "'").replace("\u2018", "'")


def read_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    return raw.replace("\r\n", "\n").replace("\r", "\n")


def iter_inputs(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = sorted(name for name in dirnames if name != ".git" and not name.startswith("."))
        for name in sorted(filenames):
            if name.startswith("."):
                continue
            if Path(name).suffix.lower() in TEXT_SUFFIXES:
                found.append(Path(dirpath) / name)
    return found


def label_for(path: Path, root: Path) -> str:
    if root.is_file():
        return root.as_posix()
    return f"{root.as_posix()}/{path.relative_to(root).as_posix()}"


def _strip_frontmatter_lines(lines: list[str]) -> tuple[list[tuple[int, str]], int]:
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                return [(n, lines[n - 1]) for n in range(idx + 2, len(lines) + 1)], idx + 1
    return [(n, lines[n - 1]) for n in range(1, len(lines) + 1)], 0


def _next_nonempty_line(lines: list[str], start_idx: int) -> str:
    for idx in range(start_idx, len(lines)):
        candidate = lines[idx].strip()
        if candidate:
            return candidate
    return ""


def _is_list_or_block_intro(lines: list[str], line_no: int) -> bool:
    nxt = _next_nonempty_line(lines, line_no)
    if not nxt:
        return False
    return bool(LIST_ITEM_RE.match(nxt) or nxt.startswith((">", "```", "|")))


def _strip_non_prose_tokens(text: str) -> str:
    cleaned = URL_RE.sub("", text)
    cleaned = INLINE_CODE_RE.sub("", cleaned)
    cleaned = TIME_OR_RATIO_RE.sub("", cleaned)
    return cleaned


def _lint_strict_style(label: str, lines: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    body_lines, _ = _strip_frontmatter_lines(lines)
    in_fence = False
    para_lines: list[tuple[int, str]] = []

    def flush_paragraph() -> None:
        if not para_lines:
            return
        start_line = para_lines[0][0]
        joined = " ".join(text.strip() for _, text in para_lines)
        cleaned = _strip_non_prose_tokens(joined)
        sentences = [s.strip() for s in SENTENCE_SPLIT_RE.split(cleaned) if s.strip()]
        if len(sentences) > STE_MAX_PARAGRAPH_SENTENCES:
            findings.append(Finding(label, start_line, "ste-paragraph-length", para_lines[0][1]))
        for sentence in sentences:
            if len(WORD.findall(sentence)) > STE_MAX_SENTENCE_WORDS:
                findings.append(Finding(label, start_line, "ste-sentence-length", sentence))
        para_lines.clear()

    for line_no, line in body_lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            flush_paragraph()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not stripped:
            flush_paragraph()
            continue

        is_special = (
            stripped.startswith(("#", ">", "|", "---"))
            or bool(SOURCE_LINE_RE.match(stripped))
            or bool(LIST_ITEM_RE.match(stripped))
        )

        if is_special:
            flush_paragraph()
        else:
            para_lines.append((line_no, line))

        if stripped.startswith("## "):
            heading_text = stripped[3:].strip().rstrip(":.").lower()
            if heading_text in GENERIC_HEADING_LABELS:
                findings.append(Finding(label, line_no, "generic-heading", line))

        if stripped.startswith(("#", "|", ">")) or SOURCE_LINE_RE.match(stripped):
            continue

        prose = _strip_non_prose_tokens(line)
        if ":" in prose:
            ends_with_colon = prose.rstrip().endswith(":")
            if not (ends_with_colon and _is_list_or_block_intro(lines, line_no)):
                if not LIST_ITEM_RE.match(stripped):
                    findings.append(Finding(label, line_no, "inline-colon", line))
        if ELLIPSIS_RE.search(prose):
            findings.append(Finding(label, line_no, "ste-ellipsis", line))
        if "?" in prose:
            findings.append(Finding(label, line_no, "ste-question", line))
        if BARE_FIVE_DIGIT_RE.search(prose):
            findings.append(Finding(label, line_no, "ste-thousands-comma", line))

    flush_paragraph()
    return findings


def lint_text(
    label: str,
    text: str,
    surface: str | None,
    *,
    strict_style: bool = False,
) -> list[Finding]:
    findings: list[Finding] = []
    lines = text.split("\n")
    in_fence = False
    fenced_lines: set[int] = set()
    for idx, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            fenced_lines.add(idx)
            continue
        if in_fence:
            fenced_lines.add(idx)
            continue
        norm = normalise_quotes(line)
        if BANNED_VOCAB.search(line):
            findings.append(Finding(label, idx, "banned-vocab", line))
        if BANNED_PHRASE.search(norm):
            findings.append(Finding(label, idx, "banned-phrase", line))
        if FILLER_PHRASE.search(norm):
            findings.append(Finding(label, idx, "filler-phrase", line))
        if SYCOPHANCY.search(norm):
            findings.append(Finding(label, idx, "sycophancy", line))
        if VAGUE_ATTRIBUTION.search(norm):
            findings.append(Finding(label, idx, "vague-attribution", line))
        if SELF_COMMENTARY.search(norm):
            findings.append(Finding(label, idx, "self-commentary", line))
        if EM_DASH.search(line):
            findings.append(Finding(label, idx, "em-dash", line))
        if COMMA_NOT.search(line):
            findings.append(Finding(label, idx, "comma-not", line))
        if ITS_NOT_ITS.search(norm):
            findings.append(Finding(label, idx, "its-not-its", line))
        if SEMICOLON_NOT.search(norm):
            findings.append(Finding(label, idx, "semicolon-not", line))
        if SUPERFICIAL_ING.search(line):
            findings.append(Finding(label, idx, "superficial-ing", line))
        if COPULA_AVOIDANCE.search(line):
            findings.append(Finding(label, idx, "copula-avoidance", line))
        if HEDGING_ADVERB.search(norm):
            findings.append(Finding(label, idx, "hedging-adverb", line))
        if US_SPELLING.search(line):
            findings.append(Finding(label, idx, "us-spelling", line))
        if ANNOUNCING.search(line):
            findings.append(Finding(label, idx, "announcing-pair", line))
    for match in IS_NOT_TWIN.finditer(text):
        line_no = text.count("\n", 0, match.start()) + 1
        findings.append(Finding(label, line_no, "is-not-twin", lines[line_no - 1]))
    for match in FRAGMENT_NEGATION.finditer(text):
        line_no = text.count("\n", 0, match.start()) + 1
        findings.append(Finding(label, line_no, "fragment-negation", lines[line_no - 1]))
    body_lines, _ = _strip_frontmatter_lines(lines)
    body_text = "\n".join(line for _, line in body_lines)
    if surface in SECTION_SURFACES and len(WORD.findall(body_text)) > SECTION_WORD_LIMIT:
        if not any(LEVEL_TWO.match(line) for _, line in body_lines):
            for idx, line in body_lines:
                if line.strip():
                    findings.append(Finding(label, idx, "unsectioned", line))
                    break
    if strict_style:
        findings.extend(_lint_strict_style(label, lines))
    findings.sort()
    return findings


def emit(findings: list[Finding], as_json: bool) -> None:
    if as_json:
        payload = {"problems": len(findings), "findings": [item.as_dict() for item in findings]}
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return
    for item in findings:
        print(f"{item.file}:{item.line}:{item.rule}: {item.text}")
    print(f"problems: {len(findings)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="voice_lint.py",
        description=(
            "Lexical and style backstop for Lens E and STE prose. "
            "Exit 0 when clean, 1 when problems are found, 2 on a bad invocation."
        ),
    )
    parser.add_argument("path", type=Path, help="file or directory to check")
    parser.add_argument(
        "--surface",
        choices=SURFACES,
        help=(
            "analytical, professional, and note flag a file over 300 words "
            "with no level-two heading; essay skips that rule"
        ),
    )
    parser.add_argument(
        "--strict-style",
        "--ste",
        action="store_true",
        dest="strict_style",
        help=(
            "also enforce colons only before lists, STE sentence/paragraph "
            "limits, no ellipses or rhetorical questions, and thousands commas"
        ),
    )
    parser.add_argument("--json", action="store_true", help="print findings as JSON")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        return code if isinstance(code, int) else 2

    if not args.path.exists():
        print(f"path does not exist: {args.path}", file=sys.stderr)
        return 2
    if not args.path.is_file() and not args.path.is_dir():
        print(f"path is not a file or directory: {args.path}", file=sys.stderr)
        return 2

    findings: list[Finding] = []
    try:
        for path in iter_inputs(args.path):
            findings.extend(
                lint_text(
                    label_for(path, args.path),
                    read_text(path),
                    args.surface,
                    strict_style=args.strict_style,
                )
            )
    except OSError as exc:
        print(
            f"cannot read {args.path}: {exc}. Pass a file or directory this process can read.",
            file=sys.stderr,
        )
        return 2
    findings.sort()
    emit(findings, args.json)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
