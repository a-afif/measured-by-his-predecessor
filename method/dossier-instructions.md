# Instructions for the case memos

Version 1, 15 Nov 2026. Each memo analyses one dossier of events from the census, for a comparative study of how the caliphs Umar ibn al-Khattab (r. 13–23 AH) and Uthman ibn Affan (r. 23–35 AH) led and controlled the early Islamic state.

- **Leading:** setting direction and guiding and motivating people towards shared goals.
- **Controlling:** monitoring performance against standards and correcting deviations.

## What a dossier holds

JSON Lines. The first line describes the dossier. Lines with a `tenure` object are officials' tenures (who held which post, who appointed him, how he left, complaints or checks reported). Every other line is one **event**: several early reports of the same thing grouped together, with

- `caliph_acted`: whether any report has the caliph doing, deciding or saying something;
- `instruments`: what he did, from a fixed list;
- `reports`, `sources`, `transmitters`: how many reports, from which books, through which key transmitters;
- `sayf_only`: true if every report comes through Sayf ibn Umar, whose reports many scholars distrust;
- `tendency`: how many reports read as favourable, neutral or critical towards the caliph;
- `topos`: y if a report has a feature that may be literary convention (a caliph's letter quoted in full, "the first to…", round numbers);
- `versions`, `differences`: whether the reports agree;
- `summary`: what the reports say.

The events and summaries were produced by machine from English paraphrases, and about one paraphrase in twenty is wrong. Treat a single-report event as a lead, not a fact.

## The six explanations under test

The study asks how far the growth in the state's size and complexity explains the difference between the two caliphs. Rival explanations, and what would support each:

| Code | Explanation | Supporting evidence would look like |
| --- | --- | --- |
| E1 | Scale and complexity | Strain on Umar's own monitoring late in his reign; trouble concentrated in distant, fast-growing provinces; a shift from watching conduct to setting revenue targets; decisions explained by distance, numbers or newcomers |
| E2 | Personal style | The difference appears in every province and from Uthman's first year; reports that contrast the two men's temper or method |
| E3 | Kinship and elite politics | Enforcement differs for kinsmen; opposition follows who was appointed rather than where; appointments or grants explained by kinship |
| E4 | Fiscal change | Disputes centre on surplus revenue, stipends, land and grants; conquest income slowing |
| E5 | Source bias | The contrast rests on Sayf-only, single-report or chainless events; the same act is told favourably of one caliph and critically of the other; sources disagree on the facts |
| E6 | Substitution of control | Trusted men or kinsmen placed where the caliph could least monitor; trust or kinship given as a reason for an appointment in a distant or difficult province |

## Rules

1. Work only from the dossier. Use no outside knowledge of these events and no web search. If the dossier does not say something, write "not in this dossier".
2. Cite event ids for every statement of fact, in brackets: [EV-UTH-OFF-Kufa-01-E07].
3. Say how strong each piece of evidence is: how many reports and sources, whether Sayf-only, whether versions differ.
4. Write neutrally. No praise or blame of either caliph or of any Companion. Report what the sources say and where they disagree. Do not write that a caliph intended or planned something unless the events say so.
5. Do not decide which explanation is right overall. Say what this dossier's events support, what they count against, and what they cannot settle.
6. Evidence against an explanation matters as much as evidence for it. Look for it.

## The memo

Write Markdown to the output path, at most 1,100 words, with exactly these sections:

1. **Contents.** Events and tenures in the dossier; how many events have the caliph acting; how many are Sayf-only, single-report, or have differing versions.
2. **Main episodes.** The episodes that matter for leading and controlling, in date order where dates exist, each in one or two sentences with event ids.
3. **Instruments used.** A table: instrument, number of events, number that are neither Sayf-only nor single-report, and the two or three clearest event ids.
4. **Evidence on each explanation.** For each of E1 to E6: "For" and "Against" bullets with event ids and a note on strength; or "Nothing in this dossier".
5. **Conflicts between sources.** Disagreements that would change the picture, with event ids.
6. **Not found.** Things relevant to leading and controlling that one would look for in this slice and that no event reports (for example: no audit of a governor's wealth; no written terms of appointment; no consultation before a removal). State them as absences from this dossier only.
7. **To verify first.** The five to eight events most worth re-reading in Arabic before the paper relies on them, each with a reason.
