# Reading Umar's candidates outside the selection

Written 16 December 2026, **before any of them is read in Arabic**.

## Why

The exchange reading took its 555 events by rule. To see whether that selection had missed cases of an official's
conduct taken up with no complainant named, the rest of the census was searched on Uthman's side only: 18 candidates,
all read, one such case found (Abd Allah ibn Amir, a borderline one) and one with a named teller (Humran). Paper-E
says that Umar's side was not searched. On 16 December 2026 the user asked that Umar's candidates be read too.

## What is known when this is written

- Every count of paper-E, and the result of the search on Uthman's side.
- The English labels and the instrument codes of Umar's 82 candidate events, seen when the list was drawn up.
- None of their Arabic.

So this is not a blind reading, and its result is exploratory. That is said wherever the result is used.

## What is read

The 82 events that `python -I -X utf8 method/scripts/oversight_recall.py . list Umar <out.tsv>` gives: the events of
the census in which Umar acts, outside the 555, that name one of his own officials (the list of officials' tenures)
and carry an instrument of oversight or a penalty in the first coding. The same script and the same test gave
Uthman's 18. Every row of each event that the census keeps in scope or as context is read, in the Arabic of its
census passage. The reader is the main analysing session, which knows the argument of the paper.

## The questions, in order

**1. Does the event hold a case of the official row?** That is, an encounter in the sense of the frozen sheet of the
exchange reading (`method/response-reading-instructions.md`, version 1.0) in which

- the person is `an official` (list B): a man who holds an office under the caliph at the time (governor, commander,
  judge, collector, treasurer, envoy) and is accused as the holder of that office; and
- the matter is `an alleged fault of an official` (list C): others accuse him or complain of him, or the caliph
  himself finds fault with something he did.

If not, the event is `not a case`, with a line on what it tells instead. These are not cases: a man who holds no
office at the time (a son of the caliph, a poet, a private person, a captive); an order, a ruling or a sharing of
wealth with no fault found in a particular official; a question asked for information; advice asked for; an official
who only carries out the caliph's order about someone else.

**2. Is it a telling of a case the reading already holds?** The reading's cases of Umar's official row are listed in
`analysis/unasked/official-row-officials.csv`. If the event tells the same affair of the same official, it is
`already in the reading`, and the case is named. It adds nothing to any count.

**3. If it is a new case:**

- how the matter came before the caliph, by the four answers of `method/unasked-reading-rule.md` (1 seen or asked by
  the caliph himself; 2 reached him, no one named; 3 someone named or described told him; 4 not said), with the
  Arabic words that show it;
- the response, by list D of the frozen sheet, and its side (gentler, firmer, neither);
- its report, its story and its official, by `method/oversight-units-rule.md`: in particular whether the official
  is already among those counted, and whether the report is another telling of a story already counted for another
  person.

## Borderline and doubt

- Where it is doubtful that the matter is conduct in office (as with Ibn Amir's entering the pilgrim state), or that
  the man held an office at the time, the case is marked `borderline` and counted in a line of its own, as Ibn
  Amir's is.
- Where there is doubt between `not a case` and a case, or between a named teller (answer 3) and none, the choice
  **less favourable to a difference between the caliphs** is taken. On Umar's side that is `not a case`, and a named
  teller.
- Two events that tell one affair of one official are one case. Two reports of it are two reports.

## How the result is used

- Nothing changes in the counts of the selected cases (25 against 2, and everything that follows from them). They
  stay the headline.
- The cases found outside the selection are reported for the two caliphs side by side: Uthman's from the earlier
  search, Umar's from this one.
- One further line is given in each unit (case, report, story, official): the selected cases with no complainant
  named plus those found outside on both sides, against Uthman's share of the events in which a caliph acts.
  Borderline cases on either side are given in a separate line, never added silently.
- A new case in which a teller is named is listed and enters no count: the count is of cases with no complainant
  named. The number of such cases is reported for both caliphs.
- Whether the report of a new case passes the strict count (it names a transmitter, and neither that name nor its
  chain names Sayf, al-Waqidi or Abu Mikhnaf) is taken by script from the census row.

## Files

- `analysis/unasked/recall-umar-decisions.csv`: one line for each of the 82 events.
- `analysis/unasked/recall-umar-results.md`: the tally, written by script from that file.
