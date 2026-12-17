# A wider net on Uthman's side

Written 16 December 2026, **before any of these events is read and before any of their labels is seen**.

## Why

The search for cases that the selection of 555 events missed takes an event only if the first coding gave it an
instrument of oversight or a penalty. Two things found on 16 December 2026 show that this net has a hole.

1. When Uthman's 18 candidates were read again under the questions frozen for Umar's side, one case was found that
   two earlier readings without a written rule had passed over.
2. While a doublet on Umar's side was being checked, a case was seen by chance that the search could not have
   found: Umar's letter to Mujashi' ibn Mas'ud about the curtains of his wife's house (Ibn Shabba; census row R01965,
   event EV-UMA-LEAD-04-E39). The first coding gave that event only a "letter of instruction".

So an official's conduct taken up by a letter can lie in events coded as a letter of instruction and nothing more.

## What is read

Every event of the census in which Uthman acts, outside the 555, that names one of his own officials (the list of
officials' tenures), is coded with "letter of instruction", and is not among his 18 candidates. The script
`method/scripts/oversight_recall_wider.py` lists them: 40 events, about 66,000 Arabic characters. Every row of each
event that the census keeps in scope or as context is read in Arabic by the main analysing session, which knows the
argument of the paper.

## What is not read

Umar's 252 such events. A case missed there could only widen the difference, and reading them would take about
four times as long. The case seen by chance (Mujashi') is recorded and enters no count.

## The questions

Questions 1 to 3 of `method/oversight-recall-umar-rule.md`, unchanged: is it a case of the official row; is it a
telling of a case the reading already holds; if new, how the matter came before the caliph, the response and its
side, and its report, story and official.

Doubt is settled towards counting, since this is Uthman's side: an event of which it is doubtful whether it holds a
case, or whether the matter is conduct in office, is marked `borderline` and counted in the borderline line. Doubt
between a named teller and none is settled as none.

## How the result is used

- It is one-sided, so it is never mixed with the counts of the two-sided reading (Umar's 82 and Uthman's 18). It is
  given in a line of its own, "with a wider net on Uthman's side only", as a bound against the difference.
- If the wider net yields three or more cases of Uthman with no complainant named (borderline cases included), a
  random sample of 60 of Umar's 252 events is drawn by script with seed 20261216 and read under the same questions,
  with doubt on Umar's side settled as `not a case`, so that the two rates can be set side by side. No conclusion is
  drawn from the one-sided count alone in that case.
- If it yields fewer than three, Umar's events are not read, and the paper says so.

## What is known when this is written

Every count of the two-sided reading (25 against 2 selected; 29 against 3 with the cases found outside; 32 against 4
with the borderline ones). The number of events in the wider net (40 and 252) and the instrument codes of the two
groups in aggregate. No label and no Arabic of any of the 40.

So this reading is not blind and its result is exploratory. That is said wherever it is used.

## Files

Decisions: `analysis/unasked/recall-uthman-wider-decisions.csv`, in the columns of `recall-umar-decisions.csv`.
Tally: by `method/scripts/oversight_recall_umar.py`, in `analysis/unasked/recall-umar-results.md`.
