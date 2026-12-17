# Amendment 1 to the reception-tests rule (29 Nov 2026, night): written before any hit was coded

The frozen rule (`method/reception-tests-rule.md`) says the hits of test O are coded by the main session. The search with the frozen phrase list returned 632 hits in 26 of the 27 works. They are too many to read with care in one session. The coding is therefore changed as follows, **before any hit has been coded or counted**:

1. Every hit is coded by blind readers: lean `claude -p` sessions (Claude Sonnet 5.5) given only the sheet `method/omission-reading-sheet.md` (frozen before the first reader runs) and their batch. They are not told the question of the study or which caliph it concerns.
2. The main session reads on the page every hit a reader codes as `kind = report` with `reason = sensitivity`, and settles its codes, giving a reason for each change.
3. The main session also reads a sample of 10% of the other hits, drawn with seed 20261129, to estimate how many sensitive omissions the readers missed. The number found is reported.
4. Two batches, drawn with the same seed, are read a second time by another blind reader. Agreement on `kind`, `reason` and `matter` is reported.

The measures and the outcomes fixed in advance (O1, O2, and the three rules under "Fixed in advance") are unchanged.
