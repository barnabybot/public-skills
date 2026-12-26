# Structural AI Tells (Source-Aware Scans)

Adapted from EveryInc/compound-writing v2.3.0 (MIT). Run these four scans BEFORE `voice_lint.py` and `ai-voice-detection.md`, because lexical edits are wasted when a claim itself changes.

## 1. Provenance against the source

Every factual claim must trace to primary source material. Treat any storyboard, outline, or prior draft as an unverified claim to check against underlying data.

Flag:
- Any claim with no supporting source line.
- Any claim that rounds, merges, or widens what the source states.
- Exhaustive lists the source does not close.
- Unstated derived figures (must be explicitly marked as derived or audited via `number_audit.py`).

## 2. Epistemic inflation

Match sentence certainty to evidence certainty. Keep conditionals conditional.

Flag:
- Source hedges hardened into flat assertions.
- Correlations stated as causes.
- Single observations widened into patterns, trends, or rules.
- Superlatives or totalising claims ("every", "always", "the whole ranking") over a sample.
- Claims contradicting a qualification made elsewhere in the same piece (read end to end).

Fix by naming the exact limit ("This table cannot identify who pays") rather than vague hedging.

## 3. Performed voice

Flag signature voice moves supplied mechanically on cue:

- Evenly spaced fragments doing no work in material that calls for none.
- Content-free asides or jokes that cut with zero loss.
- Direct judgements ("this is a mess") on unexamined material.
- Decorative first-person attached to no action by the writer.
- False investigative reporting: framing a book summary or secondary source as if the writer conducted the primary research ("After all that, I wanted to know what he listened to", "I went looking... I found..."). Keep first-person "I" for your own reactions, takeaways, website work, and curated lists; credit the book, author, or archive for the underlying reporting.

## 4. Argument self-commentary

Flag prose that rates its own evidence ("strikingly", "unambiguous"), signposts structure ("this section shows", "we turn now to"), labels claim status ("importantly", "worth noting"), pre-praises quotes ("a telling remark"), or narrates charts ("the chart shows").

Apply two tests:
- **Deletion test**: cut the phrase; if the paragraph says the same thing, delete it.
- **Referent test**: if "this", "here", or "that point" refers to the writing itself rather than the subject, rewrite around the subject or cut it.
