# Insight handoff contract

Seam between upstream analysis workflows and `/storyboard`. Research and
analysis seats own their models, panels and fieldwork. `/storyboard` maps their
outputs into a narrative plan for downstream drafting or optional sibling
`simplify` and `editorial-review`.

## Emitters and inputs

| Upstream source | Artefact | Enters storyboard as |
|---|---|---|
| Research deep dive | `<topic>/<slug>-deep-dive.md` | Sourced metrics, thesis read and structured extraction package |
| Committee or decision memo | `YYYY-MM-DD <topic> Decision Memo.md` | Headline call as candidate spine plus panel evidence and detail pointers |
| Project findings register | `findings-register.md` | Project or theme claims and evidence (confidential by default) |

Consume the Markdown memo or register directly so structured fields and source
pointers survive intact.

## Handoff rules

- **Source pointers.** Preserve every incoming claim's source pointer. Place
  missing or unresolved pointers in Open questions for sign-off.
- **Disclosure gate.** Every confidential or client handoff must declare
  `disclosure_status` (`cleared-public`, `internal-only` or `uncleared`) before
  choosing `voice_surface`. Public surfaces require `cleared-public`.
