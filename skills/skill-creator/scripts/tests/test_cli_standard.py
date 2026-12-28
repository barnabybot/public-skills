#!/usr/bin/env python3
"""Regression tests for single-skill cli_standard discovery."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import cli_standard  # noqa: E402


class CliStandardSingleSkillTests(unittest.TestCase):
    def test_single_skill_root_discovers_scripts_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "demo"
            (skill_dir / "scripts").mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: demo\ndescription: Demo.\n---\n\nRun `python3 scripts/run_demo.py --help`.\n",
                encoding="utf-8",
            )
            (skill_dir / "scripts" / "run_demo.py").write_text(
                "#!/usr/bin/env python3\n"
                "import argparse\n"
                "def main():\n"
                "    p = argparse.ArgumentParser(description='Short')\n"
                "    p.parse_args()\n"
                "if __name__ == '__main__':\n"
                "    main()\n",
                encoding="utf-8",
            )
            count, gaps = cli_standard.audit(skill_dir)
            self.assertEqual(count, 1)
            self.assertTrue(any("run_demo.py" in path for path, _ in gaps))


if __name__ == "__main__":
    unittest.main()
