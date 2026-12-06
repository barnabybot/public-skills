#!/usr/bin/env python3
"""Compare the numbers in an input text with the numbers in its output.

    python3 skills/simplify/scripts/number_audit.py INPUT OUTPUT
        [--all-kept] [--json]

Exit 0 when every number in the output is in the input. Exit 1 when the
output contains a number the input lacks. With --all-kept, exit 1 also
when the output drops a number. Exit 2 on a bad invocation.

Numbers are compared after stripping thousands separators. 0.52, 52% and
52 stay distinct tokens.

A comma ends a number unless it is a thousands separator: a comma followed
by exactly three digits and then a non-digit. A CSV row such as
`3806,9.9,85219` stays three numbers.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

NUM = re.compile(
    r"(?:(?<![A-Za-z0-9])[-+−])?(?<![A-Za-z0-9.])(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?%?(?:x|×)?"
)


@dataclass(frozen=True)
class Audit:
    input_count: int
    output_count: int
    invented: tuple[str, ...]
    dropped: tuple[str, ...]


def numbers(text: str) -> set[str]:
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    return {m.group(0).replace(",", "").replace("−", "-") for m in NUM.finditer(text)}


def audit(input_text: str, output_text: str) -> Audit:
    found_input = numbers(input_text)
    found_output = numbers(output_text)
    invented = tuple(sorted(found_output - found_input, key=lambda token: (len(token), token)))
    dropped = tuple(sorted(found_input - found_output, key=lambda token: (len(token), token)))
    return Audit(len(found_input), len(found_output), invented, dropped)


def exit_code(result: Audit, all_kept: bool) -> int:
    if result.invented:
        return 1
    if all_kept and result.dropped:
        return 1
    return 0


def render_text(result: Audit, all_kept: bool) -> str:
    lines = [f"input numbers: {result.input_count}; output numbers: {result.output_count}"]
    if result.invented:
        lines.append(
            "in output, absent from input (invented or re-derived): "
            + ", ".join(result.invented)
        )
    if all_kept and result.dropped:
        lines.append("in input, absent from output (dropped): " + ", ".join(result.dropped))
    elif result.dropped:
        lines.append(
            "dropped from input (allowed unless --all-kept): " + ", ".join(result.dropped)
        )
    return "\n".join(lines) + "\n"


def render_json(result: Audit, all_kept: bool) -> str:
    payload = {
        "input_count": result.input_count,
        "output_count": result.output_count,
        "invented": list(result.invented),
        "dropped": list(result.dropped),
        "all_kept": all_kept,
        "status": "findings" if exit_code(result, all_kept) else "clean",
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="number_audit.py",
        description=(
            "Compare the numbers in an input text with the numbers in its output. "
            "Exit 0 when every output number is in the input. "
            "Exit 1 when the output contains a number the input lacks, "
            "or when --all-kept and the output drops a number. "
            "Exit 2 on a bad invocation. --json prints one object."
        ),
        epilog=(
            "A comma ends a number unless it is a thousands separator: "
            "a comma, then exactly three digits, then a non-digit. "
            "0.52, 52% and 52 stay distinct tokens."
        ),
    )
    parser.add_argument("input", type=Path, help="Text that holds the source numbers.")
    parser.add_argument("output", type=Path, help="Text whose numbers are checked against the input.")
    parser.add_argument(
        "--all-kept",
        action="store_true",
        help="Exit 1 when the output drops a number that is in the input.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print input_count, output_count, invented, dropped, all_kept, and status as JSON.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        if code is None or code == 0:
            return 0
        return 2

    try:
        input_text = args.input.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(
            f"cannot read the input file {args.input}: {exc}. "
            "Pass two readable text files, input then output.",
            file=sys.stderr,
        )
        return 2
    try:
        output_text = args.output.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(
            f"cannot read the output file {args.output}: {exc}. "
            "Pass two readable text files, input then output.",
            file=sys.stderr,
        )
        return 2

    result = audit(input_text, output_text)
    if args.json:
        sys.stdout.write(render_json(result, args.all_kept))
    else:
        sys.stdout.write(render_text(result, args.all_kept))
    return exit_code(result, args.all_kept)


if __name__ == "__main__":
    sys.exit(main())
