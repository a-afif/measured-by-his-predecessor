# The 31 cases "taken up with no complainant named": how each came before the caliph (1 Dec 2026)

Rule: `method/unasked-reading-rule.md` (frozen before any case was read; SHA-256 in `method/unasked-reading-rule.frozen`).
Decisions, each with the Arabic words that show it (all found word for word in the reading's text): `decisions.csv`.
Tool: `python -I -X utf8 method/scripts/unasked_cases.py . list | show <occasion> | tally`. Read by the main analysis
session, which knows the paper's argument. Exploratory, like the split it reads.

## Result

| How the matter came before the caliph | Umar | Uthman |
|---|---|---|
| 1. Seen or asked by the caliph himself | 15 | 1 |
| of which: he saw it or went to the official himself | 6 | 1 |
| of which: the official or his messenger brought it before him himself | 8 | 0 |
| of which: his standing practice of recording officials' wealth (borderline) | 1 | 0 |
| 2. It reached him, no one named | 10 | 1 |
| 3. Someone named or described told him (the readers left `brought_by` empty) | 3 | 1 |
| 4. Not said | 0 | 0 |

- **The cases in which no complainant is named fall from 28 against 3 to 25 against 2** (answers 1 and 2). Four cases
  name someone after all: al-Mughirah's letter (Utbah ibn Ghazwan), Abu al-Mukhtar's verses (the officials whose wealth
  was shared), al-Jarud's testimony (Qudamah), Jabalah ibn Amr (al-Harith over the market, under Uthman).
- **Seen or asked by the caliph himself: Umar 15, Uthman 1.** Against Uthman's share of the events in which a caliph acts
  (expected 4.4 of 16), one-sided binomial p 0.041; against his years of rule (expected 8.5), p 0.0001.
- More than half of Umar's 15 are matters the official himself brought before him (money, a gift, booty, the judge's
  dream, a late land tax); six are things he saw or went to see (the night visits to Yazid, Amr and Abu Musa; the
  curtains in Syria; Yazid's table; the rug). The one case of Uthman is Marwan disputing with Companions before him.

## Sensitivity

| Count | Umar | Uthman | expected for Uthman (share of events) | one-sided p | expected (years) | one-sided p |
|---|---|---|---|---|---|---|
| answers 1 and 2 | 25 | 2 | 7.4 | 0.010 | 14.4 | < 0.0001 |
| answers 1 and 2, without Sayf-only cases | 24 | 1 | 6.9 | 0.003 | 13.3 | < 0.0001 |
| answer 1 | 15 | 1 | 4.4 | 0.041 | 8.5 | 0.0001 |
| answer 1, the two borderline cases moved to 2 | 13 | 1 | 3.9 | 0.070 | 7.5 | 0.0004 |
| answer 1, without Sayf-only cases | 14 | 1 | 4.1 | 0.053 | 8.0 | 0.0002 |

Borderline: OU119 (Amr's wealth, under the standing practice; the letter says the wealth had "spread") and OU188
(Yazid's table: it reached him first, then he went to see). Sayf-only: OU287 (Umar) and OT337 (Uthman).

## What this means for the paper

- Write "no complainant is named", not "unasked" or "on his own knowledge", for the 25 against 2.
- The narrower claim, that Umar is told to have found the matter himself or had it brought by the official, holds at
  15 against 1 against the years-of-rule baseline in every variant, and against the share-of-events baseline only at the
  edge of chance (p 0.04 to 0.07). Say so.
- The four cases that name someone show that the readers' `brought_by` is incomplete; the official row's split by how
  the matter reached the caliph is therefore approximate. Say so, and do not lean on the complaint row's 62% and 52%.
- None of this touches the established layer: by task 3 the sound reports are too few to test it.

## What the reading does to the official row of Table 2 (1 Dec 2026)

The 28 Umar cases and 3 Uthman cases with `brought_by` empty were all firm except OT213 (lets pass). After the reading:

- No complainant named (answers 1 and 2): Umar 25 of 25 firm, Uthman 2 of 2 firm (OT230 rebukes, OT337 removes).
- Brought by someone named or described: the reading's 16/26 and 11/21, plus the four cases above (Umar OU120, OU161, OU262, all firm; Uthman OT213, lets pass): **Umar 19/29 (66%), Uthman 11/22 (50%)**; difference +15.5 points, Newcombe 95% interval -11.0 to +39.7; Fisher two-sided p 0.389 (`paperC_stats.newcombe`, `fisher`).
- Holm correction across the six situations compared in Table S3 (all reports): the official row's p 0.025 becomes 0.15 (smallest of six, times six).
- In the strict count (an event kept only if a report names a transmitter and neither it nor the chain names Sayf, al-Waqidi or Abu Mikhnaf; flags from `analysis/response-cell-detail.md`): no complainant named, **Umar 18, Uthman 0**; seen or asked by the caliph himself, **Umar 13, Uthman 0**; Umar's three answer-3 cases are all in the strict count.
