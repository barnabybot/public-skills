#!/usr/bin/env python3
"""Enforce structural, symlink, link, voice, byte-budget, and zero-leak invariants."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SKIP_WALK_DIRS = frozenset({
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "scratchpad",
})
BANNED_CONTEXT_FILES = frozenset({"CONTEXT.md", "CONTEXT-MAP.md"})
BANNED_LOCAL_SKILLS = frozenset({"delete-comment"})
SCAN_SUFFIXES = frozenset({
    ".md", ".py", ".sh", ".json", ".yaml", ".yml", ".toml", ".workflow", ".tmpl", ".txt",
})
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\n]+)\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
ADR_FILE_RE = re.compile(r"^\d{4}-[a-z0-9-]+\.md$")
PLACEHOLDER_MARKERS = ("<", ">", "{", "}", "*", "...", "$", "YYYY", "NNNN", "|", "~")
VAULT_TYPES = ("agents", "operations", "personal", "projects", "wiki")
BUDGET_FILE_REL = "scripts/doc-budgets.json"

ALLOWED_PUBLIC_ATTRIBUTION_RE = re.compile(
    r"(?:https?://github\.com/)?barnabybot/public-skills\b|"
    r"(?:https?://)?barnabyrobson\.org(?:/(?:skills|downloads)/?|/)?|"
    r"^author:\s*Barnaby Robson$|"
    r"By \[Barnaby Robson\]\(https://barnabyrobson\.org/?\)",
    re.IGNORECASE,
)

LEAK_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "private-user-path",
        re.compile(r"(?:^|[\s\"'`(=:])(?:/Users|/home)/(?!(?:x|dev|test|user|alice|bob|example|\[|<)/)[A-Za-z0-9._-]+/"),
    ),
    (
        "private-vault-or-cloud-path",
        re.compile(
            r"(?:~|/root|\$HOME)?/[Oo]bsidian/|"
            r"Library/Mobile Documents/com~apple~CloudDocs|"
            r"/root/\.(?:hermes|openclaw)\b"
        ),
    ),
    (
        "private-store",
        re.compile(r"\.kdbx\b|\bkeepassxc\b", re.IGNORECASE),
    ),
    (
        "credential",
        re.compile(
            r"-----BEGIN (?:[A-Z ]*PRIVATE KEY|OPENSSH)|"
            r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16})\b"
        ),
    ),
    (
        "private-organisation",
        re.compile(r"\bkpmg\b|\brobson\.barnaby@|\bhermes\b", re.IGNORECASE),
    ),
    (
        "non-doc-ipv4",
        re.compile(
            r"\b(?!(?:127\.|0\.0\.0\.0\b|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.))"
            r"(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"
        ),
    ),
    (
        "pii-uk-postcode",
        re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]?\s\d[A-Z]{2}\b", re.IGNORECASE),
    ),
    (
        "pii-hkid",
        re.compile(r"\b[A-Z]{1,2}\d{6}\s*\(\s*[0-9A]\s*\)", re.IGNORECASE),
    ),
    (
        "pii-id-number",
        re.compile(
            r"(?i)\b(?:passport|national\s+id)\s*(?:no\.?|number|#)\b"
            r"\s*[:#-]?\s*(?=[A-Z0-9\-]*\d)[A-Z0-9][A-Z0-9\-]{2,24}"
        ),
    ),
    (
        "pii-trial-default",
        re.compile(
            r"\b(?:my\s+trials?|personal\s+defaults?|trial\s+settings|author(?:'s|’s)\s+measured)\b",
            re.IGNORECASE,
        ),
    ),
)

PERSONAL_NAME_RE = re.compile(r"\bbarnaby\b", re.IGNORECASE)
PHONE_RE = re.compile(
    r"(?<![\w+])\+(?:852[\s.\-]?\d{4}[\s.\-]?\d{4}|44[\s.\-]?7\d{3}[\s.\-]?\d{6}|(?:[\s.\-]?\d){9,15})(?![\s.\-]?\d)"
)
LEAK_SELF_EXCLUDED = frozenset({
    "scripts/check_public_hygiene.py",
    "scripts/test_public_hygiene.py",
})


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    message: str


def _parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return {}
    result: dict[str, str] = {}
    current_key: str | None = None
    buf: list[str] = []
    for raw in lines[1:end]:
        if re.match(r"^[A-Za-z_][A-Za-z0-9_-]*:", raw):
            if current_key is not None:
                result[current_key] = " ".join(buf).strip()
            key, _, val = raw.partition(":")
            current_key = key.strip()
            cleaned = val.strip()
            buf = [] if cleaned in {">", ">-", "|", "|-", ""} else [cleaned.strip("\"'")]
        elif current_key is not None and raw.startswith((" ", "\t")):
            buf.append(raw.strip())
    if current_key is not None:
        result[current_key] = " ".join(buf).strip()
    return result


def check_root_symlinks(repo: Path) -> list[Finding]:
    findings: list[Finding] = []
    agents = repo / "AGENTS.md"
    if not agents.is_file():
        findings.append(Finding("AGENTS.md", 0, "root-agents-missing", "Root AGENTS.md is missing."))
        return findings
    for alias in ("CLAUDE.md", "GEMINI.md"):
        p = repo / alias
        if not p.is_symlink():
            findings.append(Finding(alias, 0, "root-symlink", f"{alias} must be a symlink to AGENTS.md."))
        else:
            target = os.readlink(p)
            if target != "AGENTS.md":
                findings.append(Finding(alias, 0, "root-symlink", f"{alias} points to {target!r}, expected 'AGENTS.md'."))
    return findings


def check_instruction_files(repo: Path) -> list[Finding]:
    findings: list[Finding] = []
    for dirpath, dirnames, filenames in os.walk(repo):
        rel_dir = Path(dirpath).relative_to(repo)
        dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_WALK_DIRS]
        names = set(filenames)
        prefix = "" if rel_dir == Path(".") else f"{rel_dir.as_posix()}/"
        for banned in sorted(BANNED_CONTEXT_FILES & names):
            findings.append(Finding(f"{prefix}{banned}", 0, "banned-context-file", f"{banned} is forbidden."))
        if rel_dir != Path("."):
            for dup in ("CLAUDE.md", "GEMINI.md"):
                if dup in names and "AGENTS.md" in names:
                    findings.append(Finding(f"{prefix}{dup}", 0, "duplicate-instruction-file", "Keep one AGENTS.md per directory."))
    return findings


def check_local_skill_symlinks(repo: Path, *, allow_banned_local: bool = False) -> list[Finding]:
    findings: list[Finding] = []
    agents_skills = repo / ".agents" / "skills"
    if not agents_skills.is_dir():
        return findings
    canonical = sorted(p.name for p in agents_skills.iterdir() if p.is_dir())
    if not allow_banned_local:
        for name in canonical:
            if name in BANNED_LOCAL_SKILLS:
                findings.append(Finding(f".agents/skills/{name}", 0, "banned-local-skill", f"Repo-local skill {name} must be removed."))
    for mirror in (".claude/skills", ".cursor/skills"):
        mirror_dir = repo / mirror
        if not mirror_dir.is_dir():
            findings.append(Finding(mirror, 0, "missing-skill-mirror", f"Missing {mirror} directory."))
            continue
        expected_target_map = {name: f"../../.agents/skills/{name}" for name in canonical}
        seen: set[str] = set()
        for entry in sorted(mirror_dir.iterdir()):
            seen.add(entry.name)
            rel = f"{mirror}/{entry.name}"
            if entry.name not in expected_target_map:
                findings.append(Finding(rel, 0, "orphan-skill-symlink", f"Orphan entry {rel} has no .agents/skills/{entry.name}."))
                continue
            if not entry.is_symlink():
                findings.append(Finding(rel, 0, "non-symlink-mirror", f"{rel} must be a relative symlink."))
            else:
                target = os.readlink(entry)
                if target != expected_target_map[entry.name]:
                    findings.append(Finding(rel, 0, "wrong-skill-symlink", f"{rel} points to {target!r}, expected {expected_target_map[entry.name]!r}."))
        for name in canonical:
            if name not in seen:
                findings.append(Finding(f"{mirror}/{name}", 0, "missing-skill-symlink", f"Missing symlink {mirror}/{name} -> {expected_target_map[name]}."))
    return findings


def check_skills_catalogue(repo: Path) -> list[Finding]:
    findings: list[Finding] = []
    skills_dir = repo / "skills"
    if not skills_dir.is_dir():
        return [Finding("skills", 0, "missing-skills-dir", "Missing skills/ directory.")]
    readme = repo / "README.md"
    readme_text = readme.read_text(encoding="utf-8", errors="replace") if readme.is_file() else ""
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    for sdir in skill_dirs:
        skill_md = sdir / "SKILL.md"
        rel = skill_md.relative_to(repo).as_posix()
        if not skill_md.is_file():
            findings.append(Finding(rel, 0, "missing-skill-md", f"Missing {rel}."))
            continue
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        line_count = len(text.splitlines())
        if line_count > 100:
            findings.append(Finding(rel, line_count, "skill-line-ceiling", f"{rel} has {line_count} lines (ceiling: 100)."))
        fm = _parse_frontmatter(text)
        if fm.get("name") != sdir.name:
            findings.append(Finding(rel, 1, "skill-name-mismatch", f"Frontmatter name {fm.get('name')!r} != directory {sdir.name!r}."))
        desc = fm.get("description", "")
        if not desc:
            findings.append(Finding(rel, 1, "missing-description", f"{rel} lacks frontmatter description."))
        elif len(desc) > 1024:
            findings.append(Finding(rel, 1, "description-too-long", f"{rel} description is {len(desc)} chars (>1024)."))
        if f"skills/{sdir.name}/" not in readme_text:
            findings.append(Finding("README.md", 0, "readme-missing-skill", f"README.md does not list skills/{sdir.name}/ in the catalogue."))
    return findings


def check_markdown_links(repo: Path) -> list[Finding]:
    findings: list[Finding] = []
    repo_resolved = repo.resolve()
    md_files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(repo):
        rel_dir = Path(dirpath).relative_to(repo)
        dirnames[:] = [
            d for d in sorted(dirnames)
            if d not in SKIP_WALK_DIRS and d not in {"fixtures", "prompts"}
        ]
        for fname in sorted(filenames):
            if fname.endswith(".md"):
                p = Path(dirpath) / fname
                if not p.is_symlink():
                    md_files.append(p)
    for md in md_files:
        rel = md.relative_to(repo).as_posix()
        in_fence = False
        for line_no, line in enumerate(md.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for match in MD_LINK_RE.finditer(INLINE_CODE_RE.sub("", line)):
                raw_href = match.group(1).strip()
                href = raw_href.split()[0] if raw_href else ""
                if href.startswith("<") and href.endswith(">"):
                    href = href[1:-1]
                if not href or href.startswith(("http://", "https://", "mailto:", "#", "file://")):
                    continue
                target = href.split("#", 1)[0].split("?", 1)[0]
                if not target or any(m in target for m in PLACEHOLDER_MARKERS):
                    continue
                resolved = (md.parent / target).resolve()
                try:
                    resolved.relative_to(repo_resolved)
                except ValueError:
                    findings.append(Finding(rel, line_no, "link-escapes-repo", f"Link {href!r} escapes repository root."))
                    continue
                if not resolved.exists():
                    findings.append(Finding(rel, line_no, "broken-markdown-link", f"Broken relative link: {href}"))
    return findings


def check_adr_index(repo: Path) -> list[Finding]:
    findings: list[Finding] = []
    adr_dir = repo / "docs" / "adr"
    readme = adr_dir / "README.md"
    if not adr_dir.is_dir() or not readme.is_file():
        return [Finding("docs/adr/README.md", 0, "missing-adr-index", "docs/adr/README.md is missing.")]
    readme_text = readme.read_text(encoding="utf-8", errors="replace")
    adrs = sorted(p.name for p in adr_dir.iterdir() if p.is_file() and ADR_FILE_RE.match(p.name))
    for name in adrs:
        if name not in readme_text:
            findings.append(Finding("docs/adr/README.md", 0, "adr-unindexed", f"ADR {name} is not listed in docs/adr/README.md."))
    return findings


def check_domain_contracts(repo: Path) -> list[Finding]:
    findings: list[Finding] = []
    hygiene_skill = repo / "skills" / "hygiene" / "SKILL.md"
    if hygiene_skill.is_file():
        text = hygiene_skill.read_text(encoding="utf-8", errors="replace")
        links = re.findall(r"\]\((workflows/[^)]+)\)", text)
        if len(set(links)) != 4:
            findings.append(Finding("skills/hygiene/SKILL.md", 0, "hygiene-workflow-links", f"Expected 4 unique workflow links, found {len(set(links))}."))
        safety = repo / "skills" / "hygiene" / "workflows" / "safety-audit.md"
        if safety.is_file():
            checks = [int(n) for n in re.findall(r"^(\d+)\. Check:", safety.read_text(encoding="utf-8", errors="replace"), re.M)]
            if checks != list(range(1, 12)):
                findings.append(Finding("skills/hygiene/workflows/safety-audit.md", 0, "hygiene-safety-checks", f"Expected checks 1..11, found {checks}."))
        else:
            findings.append(Finding("skills/hygiene/workflows/safety-audit.md", 0, "missing-safety-audit", "Missing safety-audit.md."))

    vault_templates = repo / "skills" / "vault-setup" / "templates"
    if vault_templates.is_dir():
        for vtype in VAULT_TYPES:
            tdir = vault_templates / vtype
            tmpls = sorted(tdir.glob("*.tmpl")) if tdir.is_dir() else []
            if not tmpls:
                findings.append(Finding(f"skills/vault-setup/templates/{vtype}", 0, "missing-vault-templates", f"No .tmpl files for vault type {vtype}."))
            for tmpl in tmpls:
                if tmpl.stat().st_size == 0:
                    findings.append(Finding(tmpl.relative_to(repo).as_posix(), 0, "empty-vault-template", "Empty template file."))
    return findings


def check_steering_voice(repo: Path) -> list[Finding]:
    findings: list[Finding] = []
    targets: list[Path] = [repo / "AGENTS.md"]
    skills_dir = repo / "skills"
    if skills_dir.is_dir():
        targets.extend(sorted(skills_dir.glob("*/SKILL.md")))
    for p in targets:
        if not p.is_file():
            continue
        rel = p.relative_to(repo).as_posix()
        in_fence = False
        for line_no, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            if "\u2014" in line:
                findings.append(Finding(rel, line_no, "steering-em-dash", f"Em dash found in {rel}."))
    return findings


def _is_timezone_year(text: str) -> bool:
    digits = re.sub(r"\D", "", text)
    if len(digits) != 8 or not digits[4:].startswith(("19", "20")):
        return False
    return int(digits[2:4]) == 0 and int(digits[:2]) <= 14


def _tracked_files(repo: Path) -> list[Path]:
    if (repo / ".git").exists():
        clean_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        res = subprocess.run(
            ["git", "-C", str(repo), "ls-files", "-z"],
            capture_output=True,
            check=False,
            env=clean_env,
        )
        if res.returncode == 0 and res.stdout:
            out: list[Path] = []
            for raw in res.stdout.decode("utf-8", errors="replace").split("\0"):
                if not raw:
                    continue
                p = repo / raw
                if p.is_file() and not p.is_symlink():
                    out.append(p)
            return out
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_WALK_DIRS]
        for fname in sorted(filenames):
            p = Path(dirpath) / fname
            if p.is_file() and not p.is_symlink():
                files.append(p)
    return files


def check_public_leaks(repo: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in _tracked_files(repo):
        rel = path.relative_to(repo).as_posix()
        if rel in LEAK_SELF_EXCLUDED:
            continue
        if path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for line_no, line in enumerate(text.splitlines(), 1):
            if "personal-data:ignore" in line:
                continue
            for rule_name, pattern in LEAK_RULES:
                match = pattern.search(line)
                if match:
                    findings.append(Finding(rel, line_no, f"leak:{rule_name}", f"Matched {rule_name}: {match.group(0)[:48]!r}"))
            scrubbed = ALLOWED_PUBLIC_ATTRIBUTION_RE.sub("", line)
            if PERSONAL_NAME_RE.search(scrubbed):
                findings.append(Finding(rel, line_no, "leak:personal-attribution", "Personal name outside allowed repo/downloads URL."))
            for pm in PHONE_RE.finditer(line):
                if not _is_timezone_year(pm.group(0)):
                    findings.append(Finding(rel, line_no, "leak:pii-phone", "Phone-number shape matched."))
    return findings


def measure_doc_budgets(repo: Path) -> dict[str, int]:
    budgets: dict[str, int] = {}
    for rel in ("AGENTS.md", "README.md", "docs/adr/README.md", "docs/adr/0001-public-skills-tooling-decisions.md"):
        p = repo / rel
        if p.is_file() and not p.is_symlink():
            budgets[rel] = p.stat().st_size
    verify_dir = repo / ".agents" / "skills" / "verify-public-skills"
    if verify_dir.is_dir():
        budgets[".agents/skills/verify-public-skills"] = sum(
            p.stat().st_size for p in verify_dir.rglob("*.md") if p.is_file()
        )
    skills_dir = repo / "skills"
    if skills_dir.is_dir():
        for sdir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            total = sum(
                p.stat().st_size
                for p in sdir.rglob("*")
                if p.is_file()
                and p.suffix.lower() in {".md", ".workflow"}
                and "fixtures" not in p.parts
            )
            budgets[f"skills/{sdir.name}"] = total
    return budgets


def check_doc_budgets(repo: Path, budget_path: Path) -> list[Finding]:
    if not budget_path.is_file():
        return [Finding(budget_path.relative_to(repo).as_posix() if budget_path.is_relative_to(repo) else str(budget_path), 0, "missing-doc-budgets", "Doc budgets file not found.")]
    expected = json.loads(budget_path.read_text(encoding="utf-8")).get("budgets", {})
    actual = measure_doc_budgets(repo)
    findings: list[Finding] = []
    for key, actual_bytes in sorted(actual.items()):
        if key not in expected:
            findings.append(Finding(key, 0, "unbudgeted-doc", f"{key} ({actual_bytes}B) missing from doc-budgets.json."))
        elif actual_bytes > int(expected[key]):
            findings.append(Finding(key, 0, "doc-budget-exceeded", f"{key} is {actual_bytes}B, exceeds ceiling {expected[key]}B."))
    return findings


def run_all_checks(
    repo: Path,
    *,
    check_budgets: bool = True,
    budget_path: Path | None = None,
    allow_banned_local: bool = False,
) -> list[Finding]:
    findings: list[Finding] = []
    findings.extend(check_root_symlinks(repo))
    findings.extend(check_instruction_files(repo))
    findings.extend(check_local_skill_symlinks(repo, allow_banned_local=allow_banned_local))
    findings.extend(check_skills_catalogue(repo))
    findings.extend(check_markdown_links(repo))
    findings.extend(check_adr_index(repo))
    findings.extend(check_domain_contracts(repo))
    findings.extend(check_steering_voice(repo))
    findings.extend(check_public_leaks(repo))
    if check_budgets:
        bp = budget_path or (repo / BUDGET_FILE_REL)
        if bp.is_file():
            findings.extend(check_doc_budgets(repo, bp))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=str(Path(__file__).resolve().parents[1]), help="Repository root.")
    parser.add_argument("--budgets", default=None, help="Path to doc-budgets.json.")
    parser.add_argument("--no-budgets", action="store_true", help="Skip doc byte-budget checks.")
    parser.add_argument("--write-budgets", action="store_true", help="Write current measured sizes (+2% slack, min +100B) to doc-budgets.json.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    budget_path = Path(args.budgets) if args.budgets else repo / BUDGET_FILE_REL

    if args.write_budgets:
        measured = measure_doc_budgets(repo)
        ceilings = {k: v + max(100, int(v * 0.02)) for k, v in sorted(measured.items())}
        payload = {"measured": measured, "budgets": ceilings}
        budget_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"public_hygiene: wrote {len(ceilings)} budgets to {budget_path}")
        return 0

    findings = run_all_checks(repo, check_budgets=not args.no_budgets, budget_path=budget_path)
    if args.json:
        print(json.dumps({"ok": not findings, "count": len(findings), "findings": [asdict(f) for f in findings]}, indent=2))
    else:
        for f in findings:
            print(f"{f.path}:{f.line}: [{f.rule}] {f.message}", file=sys.stderr)
        if not findings:
            print("public_hygiene: ok (0 findings)")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
