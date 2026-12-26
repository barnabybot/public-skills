# AI Voice Detection Reference (Judgement Pass)

Run `python3 skills/editorial-review/scripts/voice_lint.py <file> --surface <surface> [--strict-style]` first. That script mechanically enforces banned vocabulary, banned phrases, filler swaps, faux-British hedging adverbs (`rather`), sycophancy, vague attributions, self-commentary phrases, US spellings, unspaced em dashes, inline colons, `X, not Y`, `It's not X, it's Y`, `is not ... It is`, semicolon-not, fragment-negation triplets, announcing-pair subheads, superficial `-ing` tails, copula avoidance, and sectioning over 300 words.

This reference covers only the residual tells that require reviewer judgement.

## Residual structural tells

- **Twin parallel-verb sentences** ("These numbers no longer describe a niche. They describe a shift."): cut the twin; the preceding evidence already makes the point.
- **Semicolon contrast without explicit negation** ("Price is sentiment; infrastructure is the trend."): rewrite as one plain affirmative sentence.
- **Phantom contrast**: any negation naming a strawman nobody claimed. Drop the negation half; never rationalise a negation-contrast as "earned" or "load-bearing".
- **Invented detail (plausibility furniture)**: unsourced enterprise vignettes ("SharePoint sites with 2014 org charts", "six-week steering committee") or round invented numbers ("ten thousand workflows"). Every concrete detail must trace to the source or be cut.
- **Balanced fence-sitting**: "on the one hand ... on the other" without picking a side. State the position and any real reservation.
- **Metronomic rhythm and neat tricolons**: identical paragraph lengths or compulsive three-item lists. Vary paragraph length and list counts.
- **Formatting excess**: boldface on every other phrase (max one bold item per paragraph), repetitive `**Header:** explanation` vertical lists where prose works better, Title Case headings (use sentence case), mixed smart/straight quotes, or decorative emoji.
- **Essay anti-scaffolding**: on the Essay surface under 1,500 words, cut unnecessary H2s and bullets so prose breathes (on Analytical and Professional surfaces over 300 words, subheadings are required).

## Voice-positive axis (Essay surface only)

Skip on Analytical, Professional, and Note surfaces, where the flat STE register is the bar. On posts and essays, flag sterile voiceless prose:

- Missing first person when the writer took the action ("I tried this and it broke").
- Reporting events without the writer's reaction or explicit judgement ("The covenant package is too loose" beats "Concerns remain").
- Smoothed-over reservations where real edges belong.
- Over-polished uniformity with zero fragments or natural mess.

## Paragraph detection heuristic

Flag any paragraph where:

1. Prompting "write about [topic]" could have produced it.
2. Nothing reflects this specific author's experience, evidence, or judgement.
3. It reads like a press release rather than speech across a table.
