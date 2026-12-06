# Storyboard workflow

Run the eight stages in order using a structured one-question-per-turn
interview rule. State what each decision changes, recommend an answer, and list
plausible alternatives. Read supplied inputs before asking, never fill
load-bearing decisions silently, and keep the draft storyboard in chat until
final sign-off.

## Stages

- **Stage 0 (Surface, hard gate).** Confirm the `voice_surface` key from
  `tweet`, `tweet_thread`, `linkedin_essay`, `analytical_essay`, `newsletter`,
  `email_internal`, `email_external`, `formal_report` or `vault_note`.
- **Stage 1 (Inputs intake).** Catalogue every supplied item as a one-liner
  with a source pointer (`[note]`, `[link]`, `[podcast]`, `[theme]`). Flag
  obvious evidence gaps and ask if ready. Fetch URLs only when explicitly
  asked; otherwise ask for the relevant passage.
- **Stage 2 (Spine claim).** Propose one concrete load-bearing sentence from
  the inputs, state what it includes and excludes, and confirm before Stage 3.
- **Stage 3 (Claims workshop).** Workshop 3 to 7 claims one per turn, showing
  the claim sentence, its role for the spine, its strongest source pointer and
  concrete fact, and a recommendation (`keep`, `amend` or `drop`). Mark one
  claim `(spine)`.
- **Stage 4 (Arc).** Propose one three-beat paragraph (opening, pivot, landing)
  plus up to two alternatives when they materially change the piece. Use
  second-person framing for `linkedin_essay` and
  situation-complication-resolution in third person for `formal_report`.
- **Stage 5 (Target length).** Propose a word or beat target from the defaults
  below and confirm any override:
  - `tweet` (1 beat, 280 chars max)
  - `tweet_thread` (5 to 9 beats)
  - `linkedin_essay` (600 to 1,500 words)
  - `analytical_essay` (600 to 1,500 words)
  - `newsletter` (800 to 1,500 words)
  - `email_internal` (80 to 200 words)
  - `email_external` (150 to 350 words)
  - `vault_note` (200 to 500 words)
  - `formal_report` (per deliverable)
- **Stage 6 (Source-fact map).** Build a table (`Claim # | Source pointer | Specific fact, quote, number or scene`). Resolve unsupported claims one by one
  (supply a source, drop the claim, or mark explicitly as the user's
  observation). Zero unresolved source pointers may remain.
- **Stage 7 (Sign-off).** Present the complete storyboard in chat for explicit
  approval. On approval, write the file with `status: approved`, print the
  saved path plus the next step (optional sibling `simplify` or
  `editorial-review`), and stop without drafting prose.
