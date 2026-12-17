# Officials' cases with no complainant named: by case, report and official (16 Dec 2026)

Made by `method/scripts/paperE_oversight_units.py` under `method/oversight-units-rule.md`, which was written
after the counts by case had been seen. Exploratory. No code of the reading is changed.

## 1. The row

| | Umar | Uthman |
| --- | --- | --- |
| Cases of an official accused of a fault | 58 | 33 |
| of which on a side (firm or gentle), no fixed penalty | 54 | 24 |
| firm, Umar | 44 of 54 |  |
| firm, Uthman |  | 13 of 24 |
| Officials those cases concern | 35 | 14 |

## 2. Cases with no complainant named, in each unit

| Count | Umar | Uthman | Uthman with Ibn Amir |
| --- | --- | --- | --- |
| No complainant named (answers 1 and 2), cases | 25 | 2 | 3 |
| No complainant named (answers 1 and 2), reports | 23 | 2 | 3 |
| No complainant named (answers 1 and 2), stories | 22 | 2 | 3 |
| No complainant named (answers 1 and 2), officials | 18 | 2 | 3 |
| Seen or asked by the caliph himself (answer 1), cases | 15 | 1 | (not in this count) |
| Seen or asked by the caliph himself (answer 1), reports | 13 | 1 | (not in this count) |
| Seen or asked by the caliph himself (answer 1), stories | 12 | 1 | (not in this count) |
| Seen or asked by the caliph himself (answer 1), officials | 10 | 1 | (not in this count) |
| The same without the two borderline cases, cases | 13 | 1 | (not in this count) |
| The same without the two borderline cases, reports | 11 | 1 | (not in this count) |
| The same without the two borderline cases, stories | 10 | 1 | (not in this count) |
| The same without the two borderline cases, officials | 10 | 1 | (not in this count) |

Three of Umar's cases stand in one report (the night visits, row R01986) and two tell one story of two
commanders (the casket of jewels). The case of Ibn Amir stands outside the 555 events of the reading; the
passage does not say how the matter reached Uthman (answer 4), so it joins the first count only.

## 3. Against each baseline

Baselines: (a) Uthman's share of the events in which a caliph acts, 27.5%; (b) his share of the years of rule,
53.3%; (c) inside the row itself, the share of each caliph's cases (or officials) with no complainant named.
(a) and (b) are one-sided binomial tests; (c) is Fisher's exact test, two-sided.

| Count | Umar : Uthman | (a) share of events | (b) years of rule |
| --- | --- | --- | --- |
| cases | 25 : 2 | expected 7.4, p 0.010 | expected 14.4, p < 0.0001 |
| cases, with Ibn Amir | 25 : 3 | expected 7.7, p 0.030 | expected 14.9, p < 0.0001 |
| cases, with Ibn Amir and the gift to Ali | 25 : 4 | expected 8.0, p 0.067 | expected 15.5, p < 0.0001 |
| reports | 23 : 2 | expected 6.9, p 0.017 | expected 13.3, p < 0.0001 |
| reports, with Ibn Amir | 23 : 3 | expected 7.2, p 0.046 | expected 13.9, p < 0.0001 |
| stories | 22 : 2 | expected 6.6, p 0.022 | expected 12.8, p < 0.0001 |
| stories, with Ibn Amir | 22 : 3 | expected 6.9, p 0.057 | expected 13.3, p < 0.0001 |
| officials | 18 : 2 | expected 5.5, p 0.057 | expected 10.7, p < 0.0001 |
| officials, with Ibn Amir | 18 : 3 | expected 5.8, p 0.130 | expected 11.2, p 0.0003 |
| seen or asked himself, cases | 15 : 1 | expected 4.4, p 0.041 | expected 8.5, p < 0.0001 |
| seen or asked himself, reports | 13 : 1 | expected 3.9, p 0.070 | expected 7.5, p 0.0004 |
| seen or asked himself, officials | 10 : 1 | expected 3.0, p 0.150 | expected 5.9, p 0.003 |

| (c) inside the row | Umar | Uthman | difference, points (95%) | Fisher p |
| --- | --- | --- | --- | --- |
| by case | 25 of 54 (46%) | 2 of 24 (8%) | +38 (+16 to +52) | 0.002 |
| by case, with Ibn Amir as a further case | 25 of 54 (46%) | 3 of 25 (12%) | +34 (+12 to +50) | 0.005 |
| by official | 18 of 35 (51%) | 2 of 14 (14%) | +37 (+7 to +56) | 0.024 |
| by official, with Ibn Amir (already among Uthman's officials) | 18 of 35 (51%) | 3 of 14 (21%) | +30 (-1 to +51) | 0.066 |

## 4. What each baseline assumes

- (a) assumes that oversight is told in proportion to everything else told of a caliph. It is the principle of
  section 4.1 of the paper (each comparison against the caliph's own record).
- (b) assumes that the two records are equally full for each year, which section 4.1 shows to be false: the
  tradition tells a third as much of Uthman for each year. It is given for description only.
- (c) assumes that the other cases of the row, those someone brought, are told at a like rate for the two. They
  are not. Of the 51 cases on a side that someone brought, 22 are Uthman's (43%), where his share of the record
  would give 14.0 (one-sided p 0.012 for so many or more). The record of the dispute of his last years holds many
  complaints against his governors, and that lowers his share with no complainant named even if nothing else
  differed. So the row holds two streams that lean opposite ways against the record as a whole: cases someone
  brought, 29 and 22 (more of Uthman's than his share); cases with no complainant named, 25 and 2 (fewer).
- No baseline is clean. The counts by report and by official are the more cautious, because cases in one
  report are not independent.
