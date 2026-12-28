#!/usr/bin/env python3
"""Fixture checks for voice_lint.py."""

from __future__ import annotations

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import voice_lint  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run(args: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = voice_lint.main(args)
    return code, out.getvalue(), err.getvalue()


def rules(payload: dict) -> list[str]:
    return [item["rule"] for item in payload["findings"]]


class VoiceLintTests(unittest.TestCase):
    def test_clean_text_passes(self) -> None:
        path = FIXTURES / "clean.md"
        code, out, err = run([str(path), "--json"])
        self.assertEqual(err, "")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload, {"problems": 0, "findings": []})

        code, out, err = run([str(path), "--surface", "analytical"])
        self.assertEqual(code, 0, out)
        self.assertIn("problems: 0", out)

    def test_each_rule_on_its_fixture(self) -> None:
        cases = {
            "banned-vocab.md": ["banned-vocab", "banned-vocab", "banned-vocab"],
            "banned-phrase.md": ["banned-phrase", "banned-phrase", "banned-phrase"],
            "em-dash.md": ["em-dash"],
            "comma-not.md": ["comma-not"],
            "is-not-twin.md": ["is-not-twin", "is-not-twin"],
            "announcing-pair.md": ["announcing-pair"],
            "us-spelling.md": ["us-spelling", "us-spelling", "us-spelling"],
        }
        for name, expected in cases.items():
            code, out, err = run([str(FIXTURES / name), "--json"])
            self.assertEqual(err, "", name)
            self.assertEqual(code, 1, name)
            payload = json.loads(out)
            self.assertEqual(rules(payload), expected, name)
            for item in payload["findings"]:
                self.assertIn(item["text"], (FIXTURES / name).read_text(encoding="utf-8"))

    def test_text_output_prints_file_line_rule_and_line(self) -> None:
        path = FIXTURES / "comma-not.md"
        code, out, err = run([str(path)])
        self.assertEqual(code, 1)
        self.assertEqual(err, "")
        line = out.splitlines()[0]
        self.assertTrue(line.startswith(f"{path.as_posix()}:1:comma-not: "))
        self.assertIn("customer base, not a price curve", line)
        self.assertEqual(out.splitlines()[-1], "problems: 1")

    def test_is_not_twin_lines_are_the_opening_sentence(self) -> None:
        code, out, _err = run([str(FIXTURES / "is-not-twin.md"), "--json"])
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertEqual([item["line"] for item in payload["findings"]], [1, 3])
        self.assertIn("levy", payload["findings"][0]["text"])
        self.assertIn("total", payload["findings"][1]["text"])

    def test_essay_skips_sectioning_and_other_surfaces_apply_it(self) -> None:
        long_path = FIXTURES / "unsectioned.md"
        code, out, _err = run([str(long_path), "--surface", "essay", "--json"])
        self.assertEqual(code, 0, out)
        self.assertEqual(json.loads(out)["findings"], [])

        code, out, _err = run([str(long_path), "--json"])
        self.assertEqual(code, 0, out)

        for surface in ("analytical", "professional", "note"):
            code, out, _err = run([str(long_path), "--surface", surface, "--json"])
            self.assertEqual(code, 1, surface)
            payload = json.loads(out)
            self.assertEqual(rules(payload), ["unsectioned"], surface)

        code, out, _err = run([str(FIXTURES / "sectioned.md"), "--surface", "analytical", "--json"])
        self.assertEqual(code, 0, out)

    def test_directory_reports_each_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy(FIXTURES / "clean.md", root / "clean.md")
            shutil.copy(FIXTURES / "em-dash.md", root / "em-dash.md")
            code, out, err = run([str(root), "--json"])
        self.assertEqual(code, 1)
        self.assertEqual(err, "")
        payload = json.loads(out)
        self.assertEqual(rules(payload), ["em-dash"])
        self.assertTrue(payload["findings"][0]["file"].endswith("em-dash.md"))

    def test_banned_list_and_british_spellings(self) -> None:
        for word in voice_lint.BANNED_WORDS:
            found = voice_lint.lint_text("w.md", f"The table shows {word} today.", None)
            self.assertIn("banned-vocab", [item.rule for item in found], word)
        for phrase in voice_lint.BANNED_PHRASES:
            found = voice_lint.lint_text("p.md", phrase, None)
            self.assertIn("banned-phrase", [item.rule for item in found], phrase)
        for word in (
            "organize",
            "organized",
            "organizing",
            "organization",
            "organizer",
            "analyze",
            "analyzed",
            "analyzing",
            "behavior",
            "behaviors",
            "utilize",
            "emphasize",
            "prioritize",
            "optimize",
            "summarize",
            "color",
            "favor",
            "modeling",
            "canceled",
            "defense",
        ):
            found = voice_lint.lint_text("s.md", f"The table will {word} today.", None)
            self.assertIn("us-spelling", [item.rule for item in found], word)
        for word in (
            "organise",
            "organised",
            "organisation",
            "analyse",
            "analysed",
            "behaviour",
            "emphasise",
            "prioritise",
            "optimise",
            "summarise",
            "colour",
            "favour",
            "modelling",
            "cancelled",
            "defence",
        ):
            found = voice_lint.lint_text("s.md", f"The table will {word} today.", None)
            self.assertEqual(found, [], word)

    def test_expanded_lexical_and_structural_rules(self) -> None:
        samples = [
            ("It's not a treasury question, it's a market issue.", "its-not-its"),
            ("These are not protocol experiments; they are scaled firms.", "semicolon-not"),
            ("Not all of it. Not by force. But enough to shift margin.", "fragment-negation"),
            ("The bank cut 5,000 jobs, highlighting cost pressure.", "superficial-ing"),
            ("The index serves as a benchmark for funds.", "copula-avoidance"),
            ("In order to cut costs, the firm closed two plants.", "filler-phrase"),
            ("Great question. The tariff rose by 4%.", "sycophancy"),
            ("Industry reports suggest margins fell in Q3.", "vague-attribution"),
            ("The chart shows prices rose in 2024.", "self-commentary"),
            ("The design looked rather pedestrian in the showroom.", "hedging-adverb"),
        ]
        for text, expected in samples:
            found = [item.rule for item in voice_lint.lint_text("x.md", text, None)]
            self.assertIn(expected, found, text)

        clean_cases = [
            "Buy a grape model rather than a tangerine one.",
            "> \u201cWe make progress by eliminating things.\u201d",
            "<blockquote>\n<p>\u201cWe make progress by eliminating things.\u201d</p>\n<cite>Steve Jobs</cite>\n</blockquote>",
        ]
        for text in clean_cases:
            self.assertEqual(voice_lint.lint_text("ok.md", text, None), [], text)

    def test_strict_style_and_ste_rules(self) -> None:
        clean_ste = (
            "## Tariff levels\n\n"
            "Households paid 243,820 kWh in 2024.\n"
            "The office reviewed three factors:\n"
            "- Price.\n"
            "- Volume.\n"
            "- Timing.\n\n"
            "Source: IEA 2024 table at https://example.com/iea.\n"
        )
        self.assertEqual(
            voice_lint.lint_text("clean.md", clean_ste, "analytical", strict_style=True),
            [],
        )

        clean_spaced_dash = "The price moved — and the median held.\n"
        self.assertEqual(
            voice_lint.lint_text("spaced.md", clean_spaced_dash, "analytical", strict_style=True),
            [],
        )

        strict_cases = [
            ("The price moved—and the median held.", "em-dash"),
            ("The price moved: the median held.", "inline-colon"),
            ("The office reviewed 243820 households in 2024.", "ste-thousands-comma"),
            ("The price rose... and volume fell.", "ste-ellipsis"),
            ("Why did the tariff fall in 2024?", "ste-question"),
            (
                "One two three four five six seven eight nine ten eleven twelve thirteen "
                "fourteen fifteen sixteen seventeen eighteen nineteen twenty twenty-one "
                "twenty-two twenty-three twenty-four twenty-five twenty-six words.",
                "ste-sentence-length",
            ),
            (
                "Sentence one holds. Sentence two holds. Sentence three holds. "
                "Sentence four holds. Sentence five holds. Sentence six holds. "
                "Sentence seven breaks the cap.",
                "ste-paragraph-length",
            ),
            ("## Background\n\nPrices rose in 2024.", "generic-heading"),
        ]
        for text, expected in strict_cases:
            found = [
                item.rule
                for item in voice_lint.lint_text("s.md", text, None, strict_style=True)
            ]
            self.assertIn(expected, found, text)

        fm_unsectioned = "---\nvoice_surface: analytical\n---\n" + ("word " * 310)
        fm_findings = voice_lint.lint_text("fm.md", fm_unsectioned, "analytical")
        self.assertEqual([(f.line, f.rule) for f in fm_findings], [(4, "unsectioned")])

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "sample.md"
            target.write_text("The price moved—and held.\n", encoding="utf-8")
            code, out, err = run([str(target), "--ste", "--json"])
        self.assertEqual(code, 1)
        self.assertEqual(err, "")
        self.assertIn("em-dash", rules(json.loads(out)))

    def test_bad_invocation(self) -> None:
        code, _out, err = run([])
        self.assertEqual(code, 2)
        self.assertIn("path", err.lower())

        code, _out, err = run(["--surface", "blog", "clean.md"])
        self.assertEqual(code, 2)
        self.assertIn("blog", err)

        code, _out, err = run(["--json"])
        self.assertEqual(code, 2)

        missing = FIXTURES / "no-such-file.md"
        code, out, err = run([str(missing)])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("does not exist", err)

    def test_unreadable_input_names_the_next_step(self) -> None:
        target = FIXTURES / "clean.md"
        with mock.patch.object(voice_lint, "read_text", side_effect=OSError("denied")):
            code, out, err = run([str(target)])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("cannot read", err)
        self.assertIn("Pass a file or directory", err)


if __name__ == "__main__":
    unittest.main()
