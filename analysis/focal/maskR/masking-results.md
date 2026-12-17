# The masking test of module R: results

Built by `method/scripts/score_masking.py` under `method/masking-test-rule.md` (frozen). Batches: R05, R06, R07, R10, R14, R22, R26, R31, R33; 158 events. Encounters marked not while caliph are left out; tellings of one exchange are joined inside an event.

## 1. Agreement on the side of the answer (the five batches read twice unmasked)

| Readings compared | Paired encounters | Side alike | Kappa |
|---|---|---|---|
| read1 / read2 | 134 | 122 (91%) | 0.85 |
| read1 / mask | 126 | 119 (94%) | 0.91 |
| read2 / mask | 132 | 126 (95%) | 0.92 |

On the 125 first-reading encounters paired in both comparisons: side alike with the second reading 115 (92%), with the masked reading 118 (94%).

**Rule 1:** masked agreement 94% against 91% unmasked: no sign that the names sway the side.

## 2. The gap between the caliphs (all nine batches)

| Reading | Umar firm | Uthman firm | Gap (points) |
|---|---|---|---|
| first (unmasked) | 37/104 (36%) | 47/116 (41%) | -4.9 |
| masked | 39/106 (37%) | 45/114 (39%) | -2.7 |

Change in the gap (masked minus first): +2.3 points; bootstrap 95% interval over events -5.1 to +10.2 (2000 resamples, seed 20261130).

On paired encounters with a side in both readings: Umar firm 32/95 first, 37/95 masked; Uthman firm 41/105 first, 44/105 masked.

**Rule 2:** the interval includes zero: no sign that the names move the comparison.

## 3. Direction of the changes (paired encounters whose side changes between gentler and firmer)

- First reading against masked reading, nine batches: in the stereotype's direction once masked (Umar firmer to gentler, Uthman gentler to firmer) 4; the reverse 6; sign test two-sided p = 0.754.
- The noise to expect, first against second unmasked reading, five batches: 5 and 0; p = 0.062.

**Rule 3:** no lean in either direction (p = 0.75).

## Description

| Scope | Encounters: first, masked | Paired | Kind of person | Matter | Response | Side |
|---|---|---|---|---|---|---|
| five batches | 140, 139 | 126 | 90% | 96% | 88% | 94% |
| nine batches | 259, 258 | 237 | 88% | 93% | 86% | 92% |
