# Amendment 1 to the rule of the wider net: the rest of Umar's events are read

Written 16 December 2026, after the sample of 60 had been read and its result seen, and **before any of the other
192 events is read and before any of their labels is seen**. The frozen rule (`oversight-recall-wider-rule.md`) is
not changed; this adds to it.

## Why

The frozen rule had 60 of Umar's 252 events of the wider net read as a random sample, so that two rates could be set
side by side, and left the other 192 unread. Paper-F therefore gives an estimate for Umar's side of the wider net
(about 17 clear and doubtful events, 95% interval 5 to 41) and a one-sided bound (29 against 7), not a count. On
16 December 2026 the user asked why the rest had not been read. They are read now, so that a count stands where the
estimate stood.

## What is known when this is written

- Everything in `analysis/unasked/recall-umar-results.md` as it stands: every count of both nets, the result of the
  sample (among 60 events one clear case, three doubtful events and one retelling), the estimate and the bound.
- The number of the remaining events (192) and their length (179,264 Arabic characters; median 593 an event).
- No label and no Arabic of any of the 192.

So this reading is not blind, and its result is exploratory, like the rest of the search.

## What is read

The 192 events of Umar's wider net that the seeded sample did not draw. `python -I -X utf8
method/scripts/oversight_recall_wider.py . rest Umar <out dir> <characters per batch>` lists them. Every row of each
event that the census keeps in scope or as context is read in Arabic by the main analysing session, which knows the
argument of the paper.

## The questions

Questions 1 to 3 of `method/oversight-recall-umar-rule.md`, as for the sample. The three classes are those that
were applied to Uthman's 40 and to the sample, in the words of the tally, now fixed before the reading:

- **A clear case:** of an official's conduct in office the caliph uses words of blame or warning, or penalises or
  removes him for it.
- **A doubtful event:** the caliph undoes, forbids for the future or queries something the official himself chose
  to do in his office, with no word that a fault was done; or he blames a proposal and not an act; or the conduct
  is doubtfully conduct in office, or the man doubtfully the holder of an office at the time; or the reproach is to
  many and to none as the holder of an office.
- **Not a case:** an order or instruction, a ruling on a point of law or of shares that the official referred, an
  appointment, a question answered, a letter to the people, and the like.

Doubt is settled as in the sample. On Umar's side a doubtful event is `not a case` with the doubt flagged, and it
enters no count of cases; doubt between a named teller and none is settled as a named teller.

**What is recorded beyond the sample's columns.** For each doubtful event the official (if there is one particular
official), the answer to "how did the matter come before the caliph", the response and its side, and its report,
story and official units are filled in, so that the doubtful events of both sides can be counted alike in every
unit. The three doubtful events of the sample were recorded without these fields; they are supplied in
`analysis/unasked/recall-umar-wider-doubt-units.csv`, from the notes already written for those events.

## How the result is used

1. **The headline does not change:** the selected cases, 25 against 2, and everything that follows from them.
2. **The comparison of the sample stays on record** as the comparison the frozen rule called for (4 of 60 against
   3 of 40). Beside it the full reading gives the same rate over all 252 of Umar's events.
3. **The estimate is set beside the count,** so that it can be seen how the estimate did: about 4 clear cases
   (0 to 23) and about 17 clear and doubtful events (5 to 41) were expected in the 252.
4. **Three lines with both nets on both sides,** in each unit (case, report, story, official), against Uthman's
   share of the events in which a caliph acts:
   - *clear cases only:* each caliph's selected cases, the cases found in the first net, and the clear cases of
     his wider net;
   - *with the borderline and the doubtful on both sides:* the same, with each caliph's borderline cases of the
     first net and the doubtful events of his wider net;
   - *least favourable to a difference:* Umar's clear cases only, Uthman's with every borderline and doubtful one.
   The same three lines are given for the narrower count, in which the caliph himself sees or asks, and inside the
   official row (the share of each caliph's cases, and officials, on a side that have no complainant named).
5. **In the paper** these counts take the place of the one-sided bound and of the scaled estimate. Both are kept in
   the supplement as what was reported before the rest was read.
6. **What will be said is fixed by the outcome, whichever it is.** If the rate of clear and doubtful events over
   Umar's 252 cannot be told apart from Uthman's 3 of 40 (Fisher's exact test, two-sided, p above 0.05), the paper
   says that the two records yield such events alike in the wider net, as the sample showed. If it can, the paper
   says which record yields more. The three lines of point 4 are reported whatever they show, with the least
   favourable one named as such.
7. A new case in which a teller is named is listed and enters no count, as in the first net. An event that retells
   a case already found adds nothing in any unit.

## Files

- Decisions: `analysis/unasked/recall-umar-wider-rest-decisions.csv`, one line for each of the 192 events, in the
  columns of `recall-umar-decisions.csv`.
- The units of the sample's three doubtful events: `analysis/unasked/recall-umar-wider-doubt-units.csv`.
- Tally: by `method/scripts/oversight_recall_umar.py`, in `analysis/unasked/recall-umar-results.md`.
