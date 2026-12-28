#!/usr/bin/env python3
"""Validate SKILL.md YAML metadata blocks against the enterprise profile or a custom JSON schema.

Exit codes:
  0  All checked skills passed validation.
  1  One or more metadata findings were reported.
  2  Invalid invocation, missing input path, or malformed schema file.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from metadata_yaml import extract_frontmatter, parse_metadata_block

DEFAULT_REQUIRED: tuple[str, ...] = (
    "version",
    "status",
    "origin",
    "origin_country",
    "service_line",
    "originator",
    "owner",
    "harnesses",
    "lock",
)

DEFAULT_ENUMS: dict[str, tuple[str, ...]] = {
    "status": ("draft", "approved", "deprecated"),
    "origin": ("global", "local", "vendor"),
    "lock": ("open", "locked"),
}

DEFAULT_LIST_FIELDS: tuple[str, ...] = (
    "harnesses",
    "contributors",
    "tested_models",
)

OPTIONAL_STRING_FIELDS: tuple[str, ...] = (
    "classification",
    "fallback",
    "parent",
    "attribution",
)

SEMVER_RE = re.compile(
    r"^(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"
    r"(?:-(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)(?:\.(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*))*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class SchemaError(ValueError):
    """Raised when a custom JSON metadata schema file is invalid."""


@dataclass(frozen=True)
class MetadataProfile:
    required: tuple[str, ...]
    enums: dict[str, tuple[str, ...]]
    list_fields: frozenset[str]
    max_review_age_days: int | None
    source: str


@dataclass(frozen=True)
class Finding:
    field: str
    rule: str
    message: str


def default_profile() -> MetadataProfile:
    return MetadataProfile(
        required=DEFAULT_REQUIRED,
        enums=dict(DEFAULT_ENUMS),
        list_fields=frozenset(DEFAULT_LIST_FIELDS),
        max_review_age_days=None,
        source="default",
    )


def _validate_string_list(value: Any, label: str, *, allow_empty: bool = False) -> tuple[str, ...]:
    if not isinstance(value, list) or (not allow_empty and not value):
        raise SchemaError(f"Schema field '{label}' must be a non-empty JSON array of strings.")
    cleaned: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise SchemaError(f"Schema field '{label}' must contain only non-empty strings.")
        cleaned.append(item.strip())
    return tuple(cleaned)


def load_schema(schema_path: Path | None) -> MetadataProfile:
    base = default_profile()
    if schema_path is None:
        return base
    if not schema_path.is_file():
        raise SchemaError(f"Schema file not found at {schema_path}. Pass a readable JSON file via --schema.")
    try:
        raw = json.loads(schema_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SchemaError(f"Could not parse schema JSON at {schema_path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise SchemaError(f"Schema file {schema_path} must contain a top-level JSON object.")

    required = base.required
    if "required" in raw:
        required = _validate_string_list(raw["required"], "required", allow_empty=True)

    enums = dict(base.enums)
    if "enums" in raw:
        raw_enums = raw["enums"]
        if not isinstance(raw_enums, dict):
            raise SchemaError("Schema field 'enums' must be a JSON object mapping field names to string arrays.")
        for key, allowed in raw_enums.items():
            if not isinstance(key, str) or not key.strip():
                raise SchemaError("Schema field 'enums' keys must be non-empty strings.")
            if allowed is None:
                enums.pop(key, None)
            else:
                enums[key] = _validate_string_list(allowed, f"enums.{key}", allow_empty=False)

    list_fields = set(base.list_fields)
    if "list_fields" in raw:
        list_fields = set(_validate_string_list(raw["list_fields"], "list_fields", allow_empty=True))

    max_age = base.max_review_age_days
    if "max_review_age_days" in raw:
        raw_age = raw["max_review_age_days"]
        if raw_age is None:
            max_age = None
        elif isinstance(raw_age, bool) or not isinstance(raw_age, int) or raw_age < 0:
            raise SchemaError("Schema field 'max_review_age_days' must be a non-negative integer or null.")
        else:
            max_age = raw_age

    return MetadataProfile(
        required=required,
        enums=enums,
        list_fields=frozenset(list_fields),
        max_review_age_days=max_age,
        source=str(schema_path),
    )


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def validate_metadata_dict(
    metadata: dict[str, Any],
    profile: MetadataProfile,
    *,
    max_age_days: int | None = None,
    today: date | None = None,
) -> list[Finding]:
    findings: list[Finding] = []
    effective_max_age = profile.max_review_age_days if max_age_days is None else max_age_days
    ref_today = today or date.today()
    missing_fields: set[str] = set()

    for key in profile.required:
        if key not in metadata or _is_missing(metadata[key]):
            missing_fields.add(key)
            findings.append(
                Finding(
                    field=key,
                    rule="missing-required",
                    message=f"Missing required metadata.{key}.",
                )
            )
            continue
        if key in profile.list_fields and isinstance(metadata[key], list) and len(metadata[key]) == 0:
            missing_fields.add(key)
            findings.append(
                Finding(
                    field=key,
                    rule="empty-list",
                    message=f"Required metadata.{key} must be a non-empty list of strings.",
                )
            )

    if "version" in metadata and "version" not in missing_fields and not _is_missing(metadata["version"]):
        version_val = metadata["version"]
        if not isinstance(version_val, str) or not SEMVER_RE.fullmatch(version_val.strip()):
            findings.append(
                Finding(
                    field="version",
                    rule="invalid-semver",
                    message=f"metadata.version {version_val!r} must be a semantic version string (X.Y.Z).",
                )
            )

    reviewed_date: date | None = None
    if "last_reviewed" in metadata and "last_reviewed" not in missing_fields and not _is_missing(metadata["last_reviewed"]):
        raw_date = metadata["last_reviewed"]
        if not isinstance(raw_date, str) or not ISO_DATE_RE.fullmatch(raw_date.strip()):
            findings.append(
                Finding(
                    field="last_reviewed",
                    rule="invalid-date",
                    message=f"metadata.last_reviewed {raw_date!r} must use YYYY-MM-DD format.",
                )
            )
        else:
            try:
                reviewed_date = date.fromisoformat(raw_date.strip())
            except ValueError:
                findings.append(
                    Finding(
                        field="last_reviewed",
                        rule="invalid-date",
                        message=f"metadata.last_reviewed {raw_date!r} is not a valid calendar date.",
                    )
                )

    if effective_max_age is not None:
        if "last_reviewed" not in metadata or _is_missing(metadata.get("last_reviewed")):
            if "last_reviewed" not in missing_fields:
                findings.append(
                    Finding(
                        field="last_reviewed",
                        rule="missing-last-reviewed",
                        message=(
                            f"Missing metadata.last_reviewed; required when max review age ({effective_max_age} days) is configured."
                        ),
                    )
                )
        elif reviewed_date is not None:
            age_days = (ref_today - reviewed_date).days
            if age_days > effective_max_age:
                findings.append(
                    Finding(
                        field="last_reviewed",
                        rule="stale-last-reviewed",
                        message=(
                            f"metadata.last_reviewed ({reviewed_date.isoformat()}) is {age_days} days old, "
                            f"exceeding the {effective_max_age}-day limit."
                        ),
                    )
                )

    for key in sorted(profile.list_fields):
        if key not in metadata or key in missing_fields or metadata[key] is None:
            continue
        val = metadata[key]
        if not isinstance(val, list):
            findings.append(
                Finding(
                    field=key,
                    rule="invalid-type",
                    message=f"metadata.{key} must be a list of strings.",
                )
            )
            continue
        allowed = profile.enums.get(key)
        for item in val:
            if not isinstance(item, str) or not item.strip():
                findings.append(
                    Finding(
                        field=key,
                        rule="invalid-list-item",
                        message=f"metadata.{key} contains an empty or non-string item.",
                    )
                )
            elif allowed is not None and item.strip() not in allowed:
                choices = ", ".join(allowed)
                findings.append(
                    Finding(
                        field=key,
                        rule="invalid-enum",
                        message=f"metadata.{key} item {item!r} is not in allowed values: {choices}.",
                    )
                )

    scalar_candidates = (
        set(profile.required) | set(profile.enums) | set(OPTIONAL_STRING_FIELDS)
    ) - set(profile.list_fields)
    for key in sorted(scalar_candidates):
        if key not in metadata or key in missing_fields:
            continue
        val = metadata[key]
        if val is None:
            if key in OPTIONAL_STRING_FIELDS or key in profile.enums:
                findings.append(
                    Finding(
                        field=key,
                        rule="empty-value",
                        message=f"metadata.{key} must be a non-empty string when present.",
                    )
                )
            continue
        if not isinstance(val, str):
            if key not in ("version", "last_reviewed"):
                findings.append(
                    Finding(
                        field=key,
                        rule="invalid-type",
                        message=f"metadata.{key} must be a string.",
                    )
                )
            continue
        cleaned = val.strip()
        if not cleaned:
            findings.append(
                Finding(
                    field=key,
                    rule="empty-value",
                    message=f"metadata.{key} must be a non-empty string.",
                )
            )
            continue
        allowed = profile.enums.get(key)
        if allowed is not None and cleaned not in allowed:
            choices = ", ".join(allowed)
            findings.append(
                Finding(
                    field=key,
                    rule="invalid-enum",
                    message=f"metadata.{key} {cleaned!r} is not in allowed values: {choices}.",
                )
            )

    return findings


def validate_skill_path(
    target: Path,
    profile: MetadataProfile,
    *,
    max_age_days: int | None = None,
    today: date | None = None,
) -> dict[str, Any]:
    skill_md = target / "SKILL.md" if target.is_dir() else target
    display_path = str(skill_md)

    if not skill_md.is_file():
        finding = Finding(
            field="SKILL.md",
            rule="missing-skill-md",
            message=f"SKILL.md not found in directory {target}.",
        )
        return {"path": display_path, "ok": False, "metadata": None, "findings": [asdict(finding)]}

    text = skill_md.read_text(encoding="utf-8", errors="replace")
    frontmatter = extract_frontmatter(text)
    if frontmatter is None:
        finding = Finding(
            field="frontmatter",
            rule="missing-frontmatter",
            message="Missing YAML frontmatter delimited by ---.",
        )
        return {"path": display_path, "ok": False, "metadata": None, "findings": [asdict(finding)]}

    has_meta, metadata = parse_metadata_block(frontmatter)
    if not has_meta:
        finding = Finding(
            field="metadata",
            rule="missing-metadata",
            message="Missing metadata: block in YAML frontmatter.",
        )
        return {"path": display_path, "ok": False, "metadata": None, "findings": [asdict(finding)]}
    if metadata is None:
        finding = Finding(
            field="metadata",
            rule="invalid-metadata",
            message="metadata: must be a YAML mapping of key-value pairs.",
        )
        return {"path": display_path, "ok": False, "metadata": None, "findings": [asdict(finding)]}

    findings = validate_metadata_dict(metadata, profile, max_age_days=max_age_days, today=today)
    return {
        "path": display_path,
        "ok": not findings,
        "metadata": metadata,
        "findings": [asdict(item) for item in findings],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Validate SKILL.md YAML metadata blocks against the default enterprise profile "
            "or a custom JSON schema file."
        ),
        epilog="Exit codes: 0 clean, 1 metadata findings, 2 invalid invocation or schema.",
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="One or more skill directories or SKILL.md file paths to validate.",
    )
    parser.add_argument(
        "--schema",
        default="",
        help="Optional path to a custom JSON schema overriding required keys, enums, list_fields, or max_review_age_days.",
    )
    parser.add_argument(
        "--max-age-days",
        type=int,
        default=None,
        help="Flag metadata.last_reviewed older than this many days (or missing when set).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured machine-readable JSON output.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.max_age_days is not None and args.max_age_days < 0:
        print(
            "Invalid --max-age-days value: pass a non-negative integer such as 90 or 180.",
            file=sys.stderr,
        )
        return 2

    schema_path = Path(args.schema).expanduser() if args.schema else None
    try:
        profile = load_schema(schema_path)
    except SchemaError as exc:
        print(
            f"Invalid metadata schema configuration; pass a valid JSON file via --schema ({exc})",
            file=sys.stderr,
        )
        return 2

    targets: list[Path] = []
    for raw_path in args.paths:
        candidate = Path(raw_path).expanduser()
        if not candidate.exists():
            print(
                f"Input path does not exist: {candidate}. Pass an existing skill directory or SKILL.md path.",
                file=sys.stderr,
            )
            return 2
        targets.append(candidate)

    results = [validate_skill_path(target, profile, max_age_days=args.max_age_days) for target in targets]
    failed = sum(1 for item in results if not item["ok"])
    effective_max_age = profile.max_review_age_days if args.max_age_days is None else args.max_age_days

    if args.as_json:
        payload = {
            "ok": failed == 0,
            "checked": len(results),
            "failed": failed,
            "schema": profile.source,
            "max_age_days": effective_max_age,
            "results": results,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0 if failed == 0 else 1

    total_findings = 0
    for item in results:
        if item["ok"]:
            print(f"PASS  {item['path']}")
        else:
            print(f"FAIL  {item['path']}")
            for finding in item["findings"]:
                total_findings += 1
                print(f"  - [{finding['rule']}] {finding['message']}")
    passed = len(results) - failed
    print(f"Checked {len(results)} skill(s): {passed} passed, {failed} failed ({total_findings} finding(s))")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
