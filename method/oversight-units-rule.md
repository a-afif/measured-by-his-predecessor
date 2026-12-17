# Counting the officials' cases by report and by official

Written 16 December 2026, **after** the counts by case had been seen (25 against 2) and after a reviewer of paper-D
showed that three of Umar's cases stand in one report. It changes no code of the reading and no answer given under
`method/unasked-reading-rule.md`. It only says how the cases already read are grouped when they are counted in
another unit. Because it was written after the results, every count made under it is exploratory and is called so.

## Why

The reading counts cases: one official, one affair. Two cases can rest on one report, and several cases can concern
one official. A count of cases therefore overstates how many independent tellings, and how many officials, stand
behind it. The paper gives the count in each unit.

## The three units

1. **Case.** As the reading built it (`analysis/response-counts.md`). Nothing is changed.
2. **Report.** Cases that stand in one and the same row of the census (one chain, one telling) are one report.
   Cases in different rows are different reports, also where they concern one official.
3. **Story.** Reports that tell one story of two different persons (a doublet) are one story. A doublet is declared
   only where the two tellings share the plot step by step and differ in the name; the shared steps are written in
   the note. Where there is doubt the reports stay apart.
4. **Official.** Cases about one person are one official. A person who is not named is a unit of his own unless the
   text identifies him. A group addressed as a group ("his governors") is one unit.

## Where a choice had to be made, the one less favourable to a difference is taken

- An unnamed governor is kept apart from a named one on Umar's side (more officials, a lower share) and joined to
  the named one on Uthman's side (fewer officials, a higher share), where the text allows either.
- A borderline case under the reading rule stays where the reading put it; the count without it is given beside it.

## The case found outside the selection

Abd Allah ibn Amir (Ibn Sa'd, Khanji edition 7/51) stands outside the 555 events of the reading. It is never added
to the counts silently: every count is given without it and with it. The same passage tells two further matters
that "reached Uthman" about him (his gift to Ali; the Ansar's talk). They concern gifts, not his province. The
count with the first of them added is given as a further line.

## Files

- `analysis/unasked/units.csv`: the cases with no complainant named, each with its report, story and official.
- `analysis/unasked/official-row-officials.csv`: every case of an official accused of a fault, with its official.
- `method/scripts/paperE_oversight_units.py` writes `analysis/unasked/units-results.md`. It stops if a case of the
  row has no line in the second file, or a line there has no case.
