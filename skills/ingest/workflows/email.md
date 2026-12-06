# Email to Markdown

Convert raw emails (`.eml`, exported text or pasted threads) into structured
Markdown notes under `<vault>/Emails/` (check the destination vault's `AGENTS.md`
first for custom folder or YAML overrides).

## Output contract

1. **Filename:** `YYYY-MM-DD <Sender or Clean Subject>.md` derived from the `Sent:` date. For batch date-prefix renames, read `date:` from YAML frontmatter and rename via `mv` (or file tools when no shell is available).
2. **Frontmatter:**
   - `categories: ["[[Emails]]"]`
   - `type: "[[Email]]"`
   - `date` (`YYYY-MM-DD`)
   - `subject`, `from`, `to`, `cc`
   - `topics`, `workstream`, `priority` (`High|Medium|Low`), `action_required` (`true|false`), `created`
   - Wikilink people who already have vault entries; keep unknown external contacts as plain text.
3. **Body structure:**
   - `# <Subject>`
   - `## Summary` (1 to 3 sentences)
   - `## Key Points`
   - `## Action Items` (Action / Owner / Due table)
   - `## Implications` (only when material)
   - `## Related`
   - Apply first-mention wikilinks (`[[Full Name|First Name]]`, `[[YYYY-MM-DD]]`) and keep later mentions plain.
4. **Triage rules (optional):** adapt [../references/triage-rules.json](../references/triage-rules.json) when classifying priority and labels in batch runs.
5. **Batching:** for large folders, split 3 to 5 emails per batch grouped by date or topic, and verify every note's YAML frontmatter parses cleanly before finishing.

## Recovery

- If the vault's `AGENTS.md` cannot be read, default to `<vault>/Emails/` and state that assumption in the report.
- If parallel workers or shell `mv` are unavailable, process the batch sequentially using file tools.
