#!/usr/bin/env python3
"""Behaviour tests for number_audit.py. No network."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

import number_audit  # noqa: E402


def run(args: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = number_audit.main(args)
    return code, out.getvalue(), err.getvalue()


def write_pair(folder: Path, source: str, draft: str) -> tuple[Path, Path]:
    src = folder / "input.md"
    draft_path = folder / "output.md"
    src.write_text(source, encoding="utf-8")
    draft_path.write_text(draft, encoding="utf-8")
    return src, draft_path


class NumberAuditTests(unittest.TestCase):
    def test_clean_pair_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "Revenue was 12.5 in 2024.\n",
                "Revenue was 12.5 in 2024.\n",
            )
            code, out, err = run([str(src), str(draft)])
        self.assertEqual(err, "")
        self.assertEqual(code, 0)
        self.assertEqual(out, "input numbers: 2; output numbers: 2\n")

    def test_dropped_number_stays_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "The set holds 12 and 7.\n",
                "The set holds 12.\n",
            )
            code, out, err = run([str(src), str(draft)])
        self.assertEqual(err, "")
        self.assertEqual(code, 0)
        self.assertEqual(
            out,
            "input numbers: 2; output numbers: 1\n"
            "dropped from input (allowed unless --all-kept): 7\n",
        )

    def test_all_kept_fails_when_a_number_drops(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "The set holds 12 and 7.\n",
                "The set holds 12.\n",
            )
            code, out, err = run([str(src), str(draft), "--all-kept"])
        self.assertEqual(err, "")
        self.assertEqual(code, 1)
        self.assertEqual(
            out,
            "input numbers: 2; output numbers: 1\n"
            "in input, absent from output (dropped): 7\n",
        )

    def test_invented_number_exits_one(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "The count is 12.\n",
                "The count is 12 and 99.\n",
            )
            code, out, err = run([str(src), str(draft)])
        self.assertEqual(err, "")
        self.assertEqual(code, 1)
        self.assertEqual(
            out,
            "input numbers: 1; output numbers: 2\n"
            "in output, absent from input (invented or re-derived): 99\n",
        )

    def test_json_reports_a_dropped_number(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "The set holds 12 and 7.\n",
                "The set holds 12.\n",
            )
            code, out, err = run([str(src), str(draft), "--json"])
        self.assertEqual(err, "")
        self.assertEqual(code, 0)
        self.assertEqual(
            json.loads(out),
            {
                "input_count": 2,
                "output_count": 1,
                "invented": [],
                "dropped": ["7"],
                "all_kept": False,
                "status": "clean",
            },
        )

    def test_json_marks_an_invented_number(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "The count is 12.\n",
                "The count is 99.\n",
            )
            code, out, err = run(["--json", str(src), str(draft)])
        self.assertEqual(code, 1)
        self.assertEqual(err, "")
        payload = json.loads(out)
        self.assertEqual(payload["invented"], ["99"])
        self.assertEqual(payload["dropped"], ["12"])
        self.assertEqual(payload["status"], "findings")

    def test_csv_row_stays_three_numbers(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "Row 3806,9.9,85219 stays three fields.\n",
                "Row 3806 and 9.9 and 85219.\n",
            )
            code, out, err = run([str(src), str(draft)])
        self.assertEqual(err, "")
        self.assertEqual(code, 0)
        self.assertEqual(out, "input numbers: 3; output numbers: 3\n")

    def test_front_matter_number_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "---\ncount: 1999\n---\nBody holds 12.\n",
                "Body holds 12.\n",
            )
            code, out, err = run([str(src), str(draft)])
        self.assertEqual(err, "")
        self.assertEqual(code, 0)
        self.assertEqual(out, "input numbers: 1; output numbers: 1\n")

    def test_percent_and_bare_number_stay_distinct(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(Path(raw), "Share was 52%.\n", "Share was 52.\n")
            code, out, err = run([str(src), str(draft)])
        self.assertEqual(err, "")
        self.assertEqual(code, 1)
        self.assertIn("invented or re-derived): 52\n", out)
        self.assertIn("dropped from input (allowed unless --all-kept): 52%\n", out)

    def test_unicode_minus_matches_hyphen(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(
                Path(raw),
                "The change is −5.\n",
                "The change is -5.\n",
            )
            code, out, err = run([str(src), str(draft)])
        self.assertEqual(err, "")
        self.assertEqual(code, 0)
        self.assertEqual(out, "input numbers: 1; output numbers: 1\n")

    def test_date_range_does_not_treat_hyphen_as_negative_sign(self) -> None:
        self.assertEqual(number_audit.numbers("From 2019-2024 the rate was -5%."), {"2019", "2024", "-5%"})

    def test_help_describes_the_two_paths(self) -> None:
        code, out, err = run(["--help"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Compare the numbers in an input text with the numbers in its output.", out)
        self.assertIn("--json", out)
        self.assertIn("--all-kept", out)
        self.assertIn("input", out)
        self.assertIn("output", out)

    def test_no_paths_exits_two(self) -> None:
        code, out, err = run([])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("input", err)
        self.assertIn("output", err)
        self.assertGreaterEqual(len(err.strip()), 20)

    def test_one_path_exits_two(self) -> None:
        code, out, err = run(["/tmp/only-input.md"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("output", err)
        self.assertGreaterEqual(len(err.strip()), 20)

    def test_missing_file_exits_two(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src = Path(raw) / "input.md"
            src.write_text("12\n", encoding="utf-8")
            missing = Path(raw) / "missing.md"
            code, out, err = run([str(src), str(missing)])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("cannot read the output file", err)
        self.assertIn(str(missing), err)
        self.assertIn("Pass two readable text files, input then output.", err)

    def test_dry_run_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            src, draft = write_pair(Path(raw), "12\n", "12\n")
            code, out, err = run([str(src), str(draft), "--dry-run"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("--dry-run", err)
        self.assertGreaterEqual(len(err.strip()), 20)


if __name__ == "__main__":
    unittest.main()
