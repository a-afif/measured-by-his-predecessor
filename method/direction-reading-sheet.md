# Sheet: which way does an early report lean? (version 1.0)

You are given short Arabic reports from an early history of the first caliphs, each with an id. Most begin with a chain of narrators («حدثني فلان عن فلان ...»), followed by the account. Work only from the report. Bring nothing from memory about these people or events.

For each report, decide two things:
1. whether it concerns the conduct of the caliph Umar ibn al-Khattab or the caliph Uthman ibn Affan in his time as caliph;
2. if it does, whether it puts him (or the officials he appointed, or a measure of his) in a good light, a bad light, or neither.

## For each report, write one JSON line with exactly these fields

```
{"rid": "...", "about": "...", "target": "...", "direction": "...", "quote": "...", "note": "..."}
```

**rid**: the id given at the head of the report.

**about**: whose conduct as caliph the report bears on.
- `Umar`: the deeds, words, decisions, character or rule of Umar as caliph, or of an official he appointed acting as his official.
- `Uthman`: the same for Uthman as caliph, or an official he appointed.
- `both`: both caliphs, for example a comparison.
- `neither`: neither caliph's conduct is at issue. Battles, conquests, other persons' deeds, dates and lists usually belong here, unless the report itself praises or faults the caliph or his official.

**target**: only if `about` is not `neither`; otherwise `-`.
- `caliph`: the caliph himself.
- `official`: an official he appointed (a governor, commander or tax collector).
- `both`: the caliph and his official.

**direction**: only if `about` is not `neither`; otherwise `-`. For `both`, code the direction toward the caliph the report is mainly about, and say which in the note.
- `critical`: the report tells of, or a speaker in it voices, a fault, wrong, complaint, charge, objection or reproach concerning the target. This holds even if the report then gives an answer to it, **unless** the answer is the main point. In that case use `favourable`.
- `favourable`: the report praises the target, tells of a merit or a good deed, defends the target, answers a charge against him, or shows him acting rightly, justly, piously or wisely.
- `neutral`: the report tells what the target did (appointed, wrote, ordered, decided) without praise or fault.

**quote**: 5 to 20 Arabic words in a row, copied exactly from the report (without vowel marks), that best show your coding. For `neither`, copy the first words of the account after the chain.

**note**: one plain, respectful sentence giving the reason for your coding.

## How to write

- One line for every report, in the order given. No report may be left out.
- Write all lines with one Write call to the output file you are given, one JSON object per line, and nothing else in the file.
- Then reply with one short paragraph: how many reports, and how many you coded `critical` and `favourable` for each caliph.
