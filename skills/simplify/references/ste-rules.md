# ASD-STE100 judgement rules for descriptive prose

Mechanical checks (sentence <=25 words, paragraph <=6 sentences, zero em dashes,
colons only before lists, no ellipses or rhetorical questions, thousands commas,
British spelling, filler swaps, banned vocabulary and phrases, sectioning over
300 words) can be enforced automatically via
`../editorial-review/scripts/voice_lint.py --ste` when sibling
`editorial-review` is installed alongside this skill. Apply the judgement rules
below that static lint cannot verify.

## Words and grammar

- **One word, one meaning:** keep technical terms consistent throughout after introducing them once.
- **No gerunds as nouns:** replace "the ranking of countries" with "the rank order", and "starting income" with "income at the start".
- **No noun clusters over three words:** unpack "household electricity price subsidy policy" into "the policy that subsidises household electricity".
- **Use articles:** keep "the" and "a" before nouns.
- **No slang, idiom, metaphor or figurative verbs:** cut phrases such as "grows teeth" or "the story runs".

## Sentences and structure

- **Finding first:** sentence one states the strongest supported claim. Move definitions of measures and units inline to first use as a short clause, never a lead definitions paragraph.
- **Active voice and subject-first:** name the actor, start with the subject, and cut throat-clearing clauses.
- **Tense:** present tense for standing facts; past tense for recorded events.
- **One topic per sentence and paragraph:** aim under 20 words per sentence; open each paragraph with its topic sentence.
- **No fragments:** write complete grammatical sentences on Analytical, Professional and Note surfaces.

## Sections and numbers

- **Subheadings (>300 words on Analytical, Professional and multi-part Notes):** one sentence-case `##` heading per ~150 words (4 to 8 words), stating the section's finding when it has one. Budget the opening lede up to 150 words above the first `##`.
- **Numerals and units:** use numerals for all counts ("7 countries"). State the full unit with the first figure ("38.0 US cents per kilowatt-hour"), then hold the short form ("4.5 cents"). Mark derived figures explicitly ("the difference is 993 hours").
- **Source line:** keep chart commentary source lines verbatim as the last line; include them in the `number_audit.py` input file when they carry figures.
