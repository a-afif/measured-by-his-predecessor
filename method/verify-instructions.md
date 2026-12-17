# Instructions for verifying key events against the Arabic

Version 1, 15 Nov 2026. The events below were chosen because the study's argument may rest on them. Each was built by machine from English paraphrases, and about one paraphrase in twenty is wrong. Your job is to establish, from the Arabic alone, what each report actually says.

Each input line is one event: its `label`, the `machine_summary` and `machine_differences` to be tested, `why_selected`, and its `reports`. Each report has `row_id`, `source`, `volume_page` (as printed in the corpus file; not yet confirmed against the printed edition), `transmitter`, the machine `paraphrase`, and the `arabic_text` of the paragraphs it was taken from (a report may cover only part of them).

## Rules

1. Work only from the Arabic text given. Use no outside knowledge of these events and no web search.
2. Translate closely. Do not smooth over an ambiguity: say that the Arabic is ambiguous and give the readings.
3. Keep each source's account separate. Never merge two reports into one statement unless they say the same thing.
4. Write neutrally: no praise or blame, no evaluative adjectives, no statement of intention the Arabic does not give. Use "according to …" throughout.
5. If the Arabic does not support something in the machine summary, say so plainly.

## Output

One JSON object per event, in the same order, as JSON Lines (UTF-8, nothing else):

| Field | Content |
| --- | --- |
| `event_id` | Copied |
| `status` | `"confirmed"` (the machine summary is right), `"corrected"` (right in outline, wrong in a detail that matters), or `"not supported"` (the Arabic does not say this) |
| `verified_summary` | 2–5 neutral sentences stating what the reports say, each claim attributed to its source and transmitter, with the row id in brackets |
| `corrections` | What the machine summary or any paraphrase got wrong, with the Arabic words that show it; `""` if nothing |
| `reports` | List, one per report: `{"row_id", "source", "volume_page", "transmitter", "says": one or two sentences, "tendency": "favourable"/"neutral"/"critical", "caliph_acts": true/false}` |
| `agreement` | `"single report"`, `"agree"`, or `"differ"`, and if they differ, on what |
| `key_quote_arabic` | The most important 6–25 consecutive Arabic words for the study's purposes, copied exactly from one report |
| `key_quote_row` | The row id it comes from |
| `key_quote_translation` | A close English translation |
| `cautions` | Anything a careful historian would flag: no chain, a single transmitter behind several reports, a formulaic or legendary feature, an ambiguous pronoun, a lacuna, a sensitive matter that needs both sides stated |
