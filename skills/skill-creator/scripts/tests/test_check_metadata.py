#!/usr/bin/env python3
"""Unit and CLI tests for check_metadata.py and validate.sh --enterprise integration."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

SKILL_MANAGER_DIR = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = SKILL_MANAGER_DIR / "scripts"
SKILLS_ROOT = SKILL_MANAGER_DIR.parents[1]
CHECK_METADATA_SCRIPT = SCRIPTS_DIR / "check_metadata.py"
VALIDATE_SH = SCRIPTS_DIR / "validate.sh"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_metadata as cm


def _write_skill(
    root: Path,
    name: str,
    metadata_yaml: str | None,
    *,
    extra_body: str = "1. Run the step.\n\n## Error recovery\n\nFallback text.\n",
) -> Path:
    skill_dir = root / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    header = [
        "---",
        f"name: {name}",
        f"description: Example skill for {name}. Use for testing metadata validation.",
    ]
    if metadata_yaml is not None:
        header.append(metadata_yaml.rstrip("\n"))
    header.append("---")
    content = "\n".join(header) + f"\n\n# {name}\n\n{extra_body}"
    (skill_dir / "SKILL.md").write_text(content, encoding="utf-8")
    return skill_dir


VALID_METADATA = """metadata:
  version: "1.2.0"
  status: approved
  origin: local
  origin_country: GB
  service_line: platform
  originator: Platform Team
  contributors:
    - Platform Team
    - Release Team
  owner: Platform Team
  harnesses:
    - claude-code
    - codex
  lock: open
  last_reviewed: "2026-11-20"
  tested_models: [model-a, "model-b"]
  classification: internal
  fallback: >-
    If helper tools are missing,
    follow the manual checklist.
"""


class ParseMetadataTests(unittest.TestCase):
    def test_parses_scalars_quotes_lists_and_block_scalars(self) -> None:
        frontmatter = (
            "name: sample\n"
            "description: Sample skill.\n"
            "metadata:\n"
            '  version: "1.0.0" # inline comment\n'
            "  status: 'approved'\n"
            "  origin: local\n"
            "  origin_country: CN-HK\n"
            "  service_line: data-platform\n"
            "  originator: \"Jane O'Neil\"\n"
            "  owner: 'Core ''Ops'' Team'\n"
            "  harnesses: [claude-code, \"codex\", 'antigravity']\n"
            "  contributors:\n"
            "    - Alice\n"
            "    - Bob # trailing comment\n"
            "  tested_models:\n"
            "  - model-x\n"
            "  - model-y\n"
            "  lock: open\n"
            "  fallback: >-\n"
            "    First folded line\n"
            "    second folded line.\n"
            "  attribution: |\n"
            "    Line one\n"
            "    Line two\n"
        )
        has_meta, parsed = cm.parse_metadata_block(frontmatter)
        self.assertTrue(has_meta)
        self.assertIsNotNone(parsed)
        assert parsed is not None
        self.assertEqual(parsed["version"], "1.0.0")
        self.assertEqual(parsed["status"], "approved")
        self.assertEqual(parsed["originator"], "Jane O'Neil")
        self.assertEqual(parsed["owner"], "Core 'Ops' Team")
        self.assertEqual(parsed["harnesses"], ["claude-code", "codex", "antigravity"])
        self.assertEqual(parsed["contributors"], ["Alice", "Bob"])
        self.assertEqual(parsed["tested_models"], ["model-x", "model-y"])
        self.assertEqual(parsed["fallback"], "First folded line second folded line.")
        self.assertEqual(parsed["attribution"], "Line one\nLine two")

    def test_handles_missing_frontmatter_and_missing_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            no_fm = root / "no-fm"
            no_fm.mkdir()
            (no_fm / "SKILL.md").write_text("# No frontmatter\n", encoding="utf-8")
            res = cm.validate_skill_path(no_fm, cm.default_profile())
            self.assertFalse(res["ok"])
            self.assertEqual(res["findings"][0]["rule"], "missing-frontmatter")

            no_meta = _write_skill(root, "no-meta", None)
            res2 = cm.validate_skill_path(no_meta, cm.default_profile())
            self.assertFalse(res2["ok"])
            self.assertEqual(res2["findings"][0]["rule"], "missing-metadata")


class ValidationRulesTests(unittest.TestCase):
    def test_valid_enterprise_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = _write_skill(Path(tmp), "enterprise-sample", VALID_METADATA)
            result = cm.validate_skill_path(skill_dir, cm.default_profile())
            self.assertTrue(result["ok"], f"enterprise fixture failed: {result['findings']}")

    def test_missing_required_fields_and_empty_harnesses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = _write_skill(
                Path(tmp),
                "incomplete",
                "metadata:\n  version: \"1.0.0\"\n  status: draft\n  harnesses: []\n",
            )
            result = cm.validate_skill_path(skill_dir, cm.default_profile())
            self.assertFalse(result["ok"])
            by_field = {f["field"]: f["rule"] for f in result["findings"]}
            self.assertEqual(by_field["harnesses"], "empty-list")
            for missing_key in ("origin", "origin_country", "service_line", "originator", "owner", "lock"):
                self.assertEqual(by_field[missing_key], "missing-required")

    def test_semver_validation(self) -> None:
        profile = cm.default_profile()
        base = {
            "status": "draft",
            "origin": "local",
            "origin_country": "GB",
            "service_line": "platform",
            "originator": "Team",
            "owner": "Team",
            "harnesses": ["codex"],
            "lock": "open",
        }
        for valid in ("0.4.0", "1.0.0", "2.3.4-rc.1", "1.2.3+build.9"):
            findings = cm.validate_metadata_dict({**base, "version": valid}, profile)
            self.assertEqual(findings, [], f"expected {valid} to pass")
        for invalid in ("1.0", "v1.0.0", "01.2.3", "1.2.3.400", "latest"):
            findings = cm.validate_metadata_dict({**base, "version": invalid}, profile)
            self.assertEqual([f.rule for f in findings], ["invalid-semver"], f"expected {invalid} to fail")

    def test_invalid_enums_on_default_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_meta = VALID_METADATA.replace("status: approved", "status: experimental")
            bad_meta = bad_meta.replace("origin: local", "origin: external")
            bad_meta = bad_meta.replace("lock: open", "lock: frozen")
            skill_dir = _write_skill(Path(tmp), "bad-enums", bad_meta)
            result = cm.validate_skill_path(skill_dir, cm.default_profile())
            self.assertFalse(result["ok"])
            rules = {(f["field"], f["rule"]) for f in result["findings"]}
            self.assertEqual(
                rules,
                {
                    ("status", "invalid-enum"),
                    ("origin", "invalid-enum"),
                    ("lock", "invalid-enum"),
                },
            )

    def test_custom_json_schema_override(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            schema_path = root / "org-schema.json"
            schema_path.write_text(
                json.dumps(
                    {
                        "required": [
                            "version",
                            "status",
                            "origin",
                            "origin_country",
                            "service_line",
                            "originator",
                            "owner",
                            "harnesses",
                            "lock",
                            "classification",
                        ],
                        "enums": {
                            "service_line": ["security", "data"],
                            "classification": ["public", "internal", "restricted"],
                            "harnesses": ["claude-code", "codex"],
                            "origin": None,
                        },
                        "max_review_age_days": 30,
                    }
                ),
                encoding="utf-8",
            )
            profile = cm.load_schema(schema_path)
            self.assertNotIn("origin", profile.enums)

            skill_dir = _write_skill(
                root,
                "custom-check",
                VALID_METADATA.replace("origin: local", "origin: custom-partner"),
            )
            res = cm.validate_skill_path(skill_dir, profile, today=date(2026, 12, 1))
            self.assertFalse(res["ok"])
            self.assertEqual([(f["field"], f["rule"]) for f in res["findings"]], [("service_line", "invalid-enum")])

            passing_dir = _write_skill(
                root,
                "custom-pass",
                VALID_METADATA.replace("service_line: platform", "service_line: security").replace(
                    "origin: local", "origin: custom-partner"
                ),
            )
            res_ok = cm.validate_skill_path(passing_dir, profile, today=date(2026, 12, 1))
            self.assertTrue(res_ok["ok"], res_ok["findings"])

    def test_stale_and_missing_last_reviewed(self) -> None:
        profile = cm.default_profile()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill_dir = _write_skill(root, "dated", VALID_METADATA)

            fresh = cm.validate_skill_path(skill_dir, profile, max_age_days=30, today=date(2026, 12, 1))
            self.assertTrue(fresh["ok"])

            stale = cm.validate_skill_path(skill_dir, profile, max_age_days=30, today=date(2027, 2, 1))
            self.assertFalse(stale["ok"])
            self.assertEqual(stale["findings"][0]["rule"], "stale-last-reviewed")

            no_date_meta = "\n".join(
                line for line in VALID_METADATA.splitlines() if not line.strip().startswith("last_reviewed:")
            )
            no_date_dir = _write_skill(root, "undated", no_date_meta)
            missing = cm.validate_skill_path(no_date_dir, profile, max_age_days=90, today=date(2026, 12, 1))
            self.assertFalse(missing["ok"])
            self.assertEqual(missing["findings"][0]["rule"], "missing-last-reviewed")

            bad_date_dir = _write_skill(
                root,
                "bad-date",
                VALID_METADATA.replace('last_reviewed: "2026-11-20"', 'last_reviewed: "2026-02-30"'),
            )
            invalid = cm.validate_skill_path(bad_date_dir, profile)
            self.assertFalse(invalid["ok"])
            self.assertEqual(invalid["findings"][0]["rule"], "invalid-date")


class CliAndValidateShTests(unittest.TestCase):
    def test_cli_json_output_and_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            recent = (date.today() - timedelta(days=5)).isoformat()
            good_dir = _write_skill(
                root,
                "good-skill",
                VALID_METADATA.replace("2026-11-20", recent),
            )
            bad_dir = _write_skill(
                root,
                "bad-skill",
                VALID_METADATA.replace("status: approved", "status: invalid-status"),
            )

            ok_proc = subprocess.run(
                [sys.executable, str(CHECK_METADATA_SCRIPT), "--max-age-days", "30", "--json", str(good_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok_proc.returncode, 0, ok_proc.stderr)
            ok_payload = json.loads(ok_proc.stdout)
            self.assertTrue(ok_payload["ok"])
            self.assertEqual(ok_payload["checked"], 1)
            self.assertEqual(ok_payload["failed"], 0)
            self.assertEqual(ok_payload["max_age_days"], 30)

            fail_proc = subprocess.run(
                [
                    sys.executable,
                    str(CHECK_METADATA_SCRIPT),
                    "--json",
                    str(good_dir / "SKILL.md"),
                    str(bad_dir),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(fail_proc.returncode, 1)
            fail_payload = json.loads(fail_proc.stdout)
            self.assertFalse(fail_payload["ok"])
            self.assertEqual(fail_payload["checked"], 2)
            self.assertEqual(fail_payload["failed"], 1)
            self.assertEqual(fail_payload["results"][1]["findings"][0]["rule"], "invalid-enum")

            missing_proc = subprocess.run(
                [sys.executable, str(CHECK_METADATA_SCRIPT), str(root / "does-not-exist")],
                capture_output=True,
                text=True,
            )
            self.assertEqual(missing_proc.returncode, 2)
            self.assertIn("does not exist", missing_proc.stderr)

            bad_age_proc = subprocess.run(
                [sys.executable, str(CHECK_METADATA_SCRIPT), "--max-age-days", "-1", str(good_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bad_age_proc.returncode, 2)
            self.assertIn("non-negative", bad_age_proc.stderr)

    def test_validate_sh_backwards_compat_and_enterprise_flags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plain_dir = _write_skill(root, "plain-skill", None)
            ent_dir = _write_skill(root, "ent-skill", VALID_METADATA)
            schema_path = root / "strict.json"
            schema_path.write_text(json.dumps({"enums": {"service_line": ["security"]}}), encoding="utf-8")

            plain_proc = subprocess.run(["bash", str(VALIDATE_SH), str(plain_dir)], capture_output=True, text=True)
            self.assertEqual(plain_proc.returncode, 0, plain_proc.stdout + plain_proc.stderr)
            self.assertNotIn("Enterprise metadata profile", plain_proc.stdout)

            ent_fail = subprocess.run(
                ["bash", str(VALIDATE_SH), "--enterprise", str(plain_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(ent_fail.returncode, 1)
            self.assertIn("FAIL  Enterprise metadata profile", ent_fail.stdout)
            self.assertIn("1 failed", ent_fail.stdout)

            ent_pass_after = subprocess.run(
                ["bash", str(VALIDATE_SH), str(ent_dir), "--enterprise"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(ent_pass_after.returncode, 0, ent_pass_after.stdout + ent_pass_after.stderr)
            self.assertIn("PASS  Enterprise metadata profile", ent_pass_after.stdout)

            schema_fail = subprocess.run(
                ["bash", str(VALIDATE_SH), str(ent_dir), "--metadata-schema", str(schema_path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(schema_fail.returncode, 1)
            self.assertIn("FAIL  Enterprise metadata profile", schema_fail.stdout)
            self.assertIn("invalid-enum", schema_fail.stdout)

            bad_schema = subprocess.run(
                ["bash", str(VALIDATE_SH), "--metadata-schema", str(root / "missing.json"), str(ent_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(bad_schema.returncode, 2)


if __name__ == "__main__":
    unittest.main()
