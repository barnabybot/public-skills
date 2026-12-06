#!/usr/bin/env python3
"""Unit tests for scripts/check_public_hygiene.py."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

import check_public_hygiene as hygiene  # noqa: E402


def _make_minimal_repo(root: Path) -> None:
    (root / "AGENTS.md").write_text("# Agents\n\nSee [README](README.md).\n", encoding="utf-8")
    os.symlink("AGENTS.md", root / "CLAUDE.md")
    os.symlink("AGENTS.md", root / "GEMINI.md")
    (root / "README.md").write_text("# public-skills\n\n- [demo](skills/demo/)\n", encoding="utf-8")
    (root / "docs" / "adr").mkdir(parents=True)
    (root / "docs" / "adr" / "0001-demo.md").write_text("# ADR 0001\n", encoding="utf-8")
    (root / "docs" / "adr" / "README.md").write_text("# ADRs\n\n- [0001](0001-demo.md)\n", encoding="utf-8")
    (root / "skills" / "demo").mkdir(parents=True)
    (root / "skills" / "demo" / "SKILL.md").write_text(
        "---\nname: demo\ndescription: Demo skill for tests.\n---\n\n# demo\n",
        encoding="utf-8",
    )
    (root / ".agents" / "skills" / "verify-demo").mkdir(parents=True)
    (root / ".agents" / "skills" / "verify-demo" / "SKILL.md").write_text(
        "---\nname: verify-demo\ndescription: Verify demo.\n---\n\n# verify-demo\n",
        encoding="utf-8",
    )
    for mirror in (".claude/skills", ".cursor/skills"):
        mdir = root / mirror
        mdir.mkdir(parents=True)
        os.symlink("../../.agents/skills/verify-demo", mdir / "verify-demo")


class PublicHygieneTests(unittest.TestCase):
    def test_minimal_clean_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            findings = hygiene.run_all_checks(root, check_budgets=False)
            self.assertEqual(findings, [])

    def test_detects_private_leaks_and_allows_public_urls(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            (root / "README.md").write_text(
                "# public-skills\n\nBy [Barnaby Robson](https://barnabyrobson.org/). Clone https://github.com/barnabybot/public-skills or visit https://barnabyrobson.org/downloads/.\n- [demo](skills/demo/)\n",
                encoding="utf-8",
            )
            (root / "skills" / "demo" / "SKILL.md").write_text(
                "---\nname: demo\nauthor: Barnaby Robson\nhomepage: https://barnabyrobson.org/downloads/\ndescription: Demo skill for tests.\n---\n\n# demo\n",
                encoding="utf-8",
            )
            self.assertEqual(hygiene.check_public_leaks(root), [])

            (root / "skills" / "demo" / "leak.md").write_text(
                "Path /Users/jdoe/secret and ~/Obsidian/Client and KPMG internal and SW1A 1AA and vault.kdbx and ask Barnaby\n",
                encoding="utf-8",
            )
            rules = {f.rule for f in hygiene.check_public_leaks(root)}
            self.assertIn("leak:private-user-path", rules)
            self.assertIn("leak:private-vault-or-cloud-path", rules)
            self.assertIn("leak:private-organisation", rules)
            self.assertIn("leak:pii-uk-postcode", rules)
            self.assertIn("leak:private-store", rules)
            self.assertIn("leak:personal-attribution", rules)

    def test_tracked_files_ignores_inherited_git_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            (root / "skills" / "demo" / "leak.md").write_text("vault.kdbx\n", encoding="utf-8")
            old = os.environ.get("GIT_DIR")
            os.environ["GIT_DIR"] = str(Path(__file__).resolve().parents[1] / ".git")
            try:
                rules = {f.rule for f in hygiene.check_public_leaks(root)}
            finally:
                if old is None:
                    os.environ.pop("GIT_DIR", None)
                else:
                    os.environ["GIT_DIR"] = old
            self.assertIn("leak:private-store", rules)

    def test_detects_broken_symlinks_and_banned_local_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            (root / "GEMINI.md").unlink()
            (root / ".agents" / "skills" / "delete-comment").mkdir(parents=True)
            rules = {f.rule for f in hygiene.run_all_checks(root, check_budgets=False)}
            self.assertIn("root-symlink", rules)
            self.assertIn("banned-local-skill", rules)

    def test_detects_skill_line_cap_broken_links_and_em_dash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            (root / "AGENTS.md").write_text("# Agents\n\nBad \u2014 dash.\n", encoding="utf-8")
            (root / "skills" / "demo" / "SKILL.md").write_text(
                "---\nname: demo\ndescription: Demo.\n---\n\nSee `[ignored](no-file.md)` and [missing](nope.md \"title\").\n**Choice** \u2014 Bad dash.\n" + ("line\n" * 100),
                encoding="utf-8",
            )
            findings = hygiene.run_all_checks(root, check_budgets=False)
            rules = {f.rule for f in findings}
            self.assertIn("steering-em-dash", rules)
            self.assertIn("skill-line-ceiling", rules)
            self.assertIn("broken-markdown-link", rules)
            broken = [f.message for f in findings if f.rule == "broken-markdown-link"]
            self.assertEqual(broken, ["Broken relative link: nope.md"])
            em_paths = {f.path for f in findings if f.rule == "steering-em-dash"}
            self.assertEqual(em_paths, {"AGENTS.md", "skills/demo/SKILL.md"})

    def test_doc_budgets_fail_when_exceeded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            bp = root / "doc-budgets.json"
            measured = hygiene.measure_doc_budgets(root)
            bp.write_text(json.dumps({"budgets": measured}), encoding="utf-8")
            self.assertEqual(hygiene.check_doc_budgets(root, bp), [])
            (root / "AGENTS.md").write_text("# Agents\n" + ("x" * 500) + "\n", encoding="utf-8")
            rules = {f.rule for f in hygiene.check_doc_budgets(root, bp)}
            self.assertIn("doc-budget-exceeded", rules)


if __name__ == "__main__":
    unittest.main()
