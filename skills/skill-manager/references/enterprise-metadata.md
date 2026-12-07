# Enterprise Metadata Profile

Opt-in YAML `metadata:` frontmatter contract for multi-team and enterprise skill libraries. Standard single-author skills remain valid with only `name:` and `description:` unless validated with `--enterprise` or `--metadata-schema`.

## Required `metadata:` fields

Every field below lives inside the top-level `metadata:` mapping of `SKILL.md`.

| Field | Type | Constraint |
|---|---|---|
| `version` | string | Semantic version `X.Y.Z` (optional `-prerelease` or `+build`) |
| `status` | enum | `draft`, `approved`, or `deprecated` |
| `origin` | enum | `global`, `local`, or `vendor` |
| `origin_country` | string | Non-empty ISO country or region code (`CN-HK`, `GB`, `GLOBAL`) |
| `service_line` | string | Non-empty owning domain, practice, or skill family |
| `originator` | string | Non-empty initial author name or team |
| `owner` | string | Non-empty accountable maintainer or team |
| `harnesses` | list of strings | Non-empty list of supported agent harnesses |
| `lock` | enum | `open` or `locked` |

## Optional `metadata:` fields

These fields are validated whenever present in `metadata:`.

| Field | Type | Constraint |
|---|---|---|
| `contributors` | list of strings | Non-empty string items |
| `last_reviewed` | date string | Valid calendar date `YYYY-MM-DD`; required when staleness checks are enabled |
| `tested_models` | list of strings | Non-empty string items |
| `classification` | string | Non-empty sensitivity label (for example `public`, `internal`, `confidential`) |
| `fallback` | string | Non-empty degraded-mode behaviour when tools are absent |
| `parent` | string | Non-empty parent skill family slug |
| `attribution` | string | Non-empty upstream source or licence credit |

## Example frontmatter

```yaml
---
name: release-notes
description: Compile changelog entries from merged pull requests. Use for release notes or version summaries.
metadata:
  version: "1.2.0"
  status: approved
  origin: local
  origin_country: GB
  service_line: platform-engineering
  originator: Platform Team
  contributors:
    - Platform Team
  owner: Release Engineering
  harnesses:
    - claude-code
    - codex
    - antigravity
  lock: open
  last_reviewed: "2026-11-15"
  tested_models:
    - frontier-a
  classification: internal
  fallback: >-
    If git history is unavailable, ask for the pull request list and draft
    grouped release notes manually.
---
```

## Custom JSON schema profiles

An organisation can enforce local taxonomies without forking `skill-manager` by passing a JSON schema file via `--schema` (or `validate.sh --metadata-schema`).

Supported top-level keys in a custom schema file are listed below.

| Key | Type | Behaviour |
|---|---|---|
| `required` | list of strings | Replaces the default required key list when present; omit to keep the default nine fields |
| `enums` | object | Maps field names to allowed string lists, merged per key over the defaults (`status`, `origin`, `lock`); set a key to `null` to clear a default enum; applies to scalars and list items |
| `list_fields` | list of strings | Replaces the default list-typed fields (`harnesses`, `contributors`, `tested_models`) |
| `max_review_age_days` | integer or `null` | Non-negative maximum age in days for `last_reviewed`; overridden by `--max-age-days` |

Example `org-metadata-schema.json`:

```json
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
    "last_reviewed"
  ],
  "enums": {
    "service_line": ["platform-engineering", "data-science", "security"],
    "classification": ["public", "internal", "restricted"]
  },
  "max_review_age_days": 180
}
```

## Validation commands

Run the deterministic stdlib validator directly or through `validate.sh`:

```bash
python3 scripts/check_metadata.py <skill-dir>
python3 scripts/check_metadata.py --schema org-metadata-schema.json --max-age-days 90 --json <skill-dir>
bash scripts/validate.sh --enterprise <skill-dir>
bash scripts/validate.sh --metadata-schema org-metadata-schema.json <skill-dir>
```

Exit codes follow [cli-standard.md](cli-standard.md).

| Code | Meaning |
|---|---|
| `0` | All checked skills satisfy the active metadata profile |
| `1` | One or more metadata findings were reported |
| `2` | Invalid invocation, unreadable path, or malformed schema file |
