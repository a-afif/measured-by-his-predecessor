# Thesis B: results of tests 1 to 4

29 Nov 2026, night. The tests and their rules were fixed in `analysis/thesis-b-design.md` section 5 before any of them was run (the user: "Approved, start the tests"). Main session; no agents. Tests 5 (reading each quoted report on the page) and 6 (script check of every number) belong to the writing steps.

## Verdict in short

**The thesis is not refuted.** Tests 1 and 3 both pass their rules, so the thesis keeps its central part. But three of the figures it was going to use are weaker than stated in the design note, and the paper must use the corrected ones:

| Figure in the design note | Corrected figure | Why |
|---|---|---|
| Umar's practice held up 22 times by Uthman's side, 8 by his critics; "his shield more than his critics' weapon" | Used **in his defence 12 times, against him 11**. Without Sayf-only and chainless reports: 7 and 6. Strict count: 5 and 3. | The first coding counted under "Uthman's side" his own open contrasts with Umar, supporters' counsel and a narrator's frame |
| 35 comparisons on continuity, **4** on severity and gentleness | **9 of the 80 comparisons (7 distinct reports) touch manner.** 5 of the 7 make Umar the firmer, 2 make Uthman the firmer. Strict count: 2 reports | Five manner comparisons had been coded under other themes |
| 37% of what is told of Umar stands in the law books, 7% of Uthman | Counting every paragraph that names the caliph, filtered or not: **46% of Umar's and 19% of Uthman's**. Umar's lead is 5.8 to 1 in the law books and 1.6 to 1 in the histories | The keyword filter took up Umar's legal paragraphs at about twice the rate of Uthman's |

## Test 1: who holds up Umar's practice (33 comparisons, read in Arabic)

My codes for all 33 are in `test1-precedent.csv`, with a note on each.

| Use | All | No Sayf-only or chainless | Strict |
|---|---|---|---|
| Uthman or his side defends an act by Umar's practice | 9 | 7 | 5 |
| A critic or objector holds Umar's practice against him | 8 | 6 | 3 |
| Both (an objector cites Umar, Uthman answers by Umar) | 3 | 0 | 0 |
| A supporter counsels him by Umar's practice (Abu Sufyan, Na'ila; two men urging severity, in Sayf) | 3 | 2 | 1 |
| Uthman himself sets his practice openly beside Umar's, or defers to Umar | 5 | 5 | 3 |
| Narrator's contrast | 5 | 3 | 2 |
| **Used in defence / used in attack** | **12 / 11** | **7 / 6** | **5 / 3** |
| Speaker on Uthman's side / on the critics' | 20 / 11 | 14 / 6 | 9 / 3 |

- **Rule:** if critics invoke Umar's practice at least as often as Uthman's side, the claim is withdrawn. By the speaker's side, the rule **passes** in all three counts (20 against 11, 14 against 6, 9 against 3).
- **But the claim as worded does not hold.** As a defence, precedent was used about as often as it was used against him (12 against 11). "His shield more than his critics' weapon" is therefore withdrawn.
- **What may be said:**
  - Both sides argued in Umar's name, about equally.
  - Those on his side also counselled him by Umar's practice.
  - Five times Uthman himself set his own practice openly beside Umar's. Example, on kin: "Umar withheld from his kin for God's sake, and I give to mine for God's sake." Another: "Who can bear what Umar bore!"
- **What this means for the thesis.** In 28 of the 33 comparisons the speaker is a participant, not a narrator. Umar is the measure for everyone in the dispute: critics, supporters, and Uthman himself. That is the "measured by the predecessor" part, and it is stronger for including Uthman's own words. The new claim is not that precedent protected him, but that **no one, Uthman included, argued about his acts in any other terms.**

## Test 2: the keyword filter on the law books

Script: `method/scripts/thesis_b_test2.py`. It counts every paragraph of the 22 census texts that names each caliph, filtered or not.

| | Paragraphs naming Umar | Naming Uthman | Ratio | Rows in scope (Umar / Uthman) | Rows per naming paragraph (Umar / Uthman) |
|---|---|---|---|---|---|
| Law and public finance (7 works) | 5,821 | 1,007 | 5.8 : 1 | 1,013 / 79 (12.8 : 1) | 0.17 / 0.08 |
| Histories (15 works) | 6,942 | 4,261 | 1.6 : 1 | 1,723 / 1,016 (1.7 : 1) | 0.25 / 0.24 |

- **Rule:** Umar's lead in the law books must be at least twice his lead in the histories. It is 5.78 ÷ 1.63 = **3.55, so the rule passes.**
- **Correction.** In the law books the filter selected Umar's paragraphs at twice the rate of Uthman's; in the histories at the same rate. So the row counts (12.8 to 1; 37% against 7%) overstate the gap, and the paper uses the paragraph counts (5.8 to 1; 46% against 19%).
- **Caution.** The name rule is the same for both caliphs. But a paragraph that names a caliph can also be one in which he only narrates a hadith, and Uthman narrates more than he rules in the Musannafs. If anything, that would understate Umar's lead in rulings.

## Test 3: like for like, without "wealth to kin or self"

Script: `method/scripts/thesis_b_test3.py`, run on `analysis/leading-counts.json`. It pools four kinds of act, each with at least 8 for each caliph: punishing a named person, a governor under complaint, land grants, and the reserved pasture.

| Count | Umar: objection told | Uthman | Fisher, two-sided |
|---|---|---|---|
| All | 34 of 99 (34%) | 41 of 63 (65%) | p 0.0002 |
| No Sayf | 34 of 97 (35%) | 34 of 52 (65%) | p 0.0005 |
| Strict | 31 of 77 (40%) | 16 of 28 (57%) | p 0.18 |

- **Rule:** Uthman's share must be above Umar's in the strict count. It is (57% against 40%), so **the rule holds.**
- **But in the strict count the difference could be chance** (28 acts of Uthman). The paper gives all three counts, and says the gap is clear in what is told as a whole and in the same direction, though not clear, in the strict count.

## Test 4: comparisons of manner

Each candidate was read in Arabic: `test4-manner.csv`.

| Report | Points to | Route | Strict |
|---|---|---|---|
| Muhammad ibn Talhah: "Umar did not compel me"; Uthman: "but I compel you" | Uthman the firmer | Ibn Abi Shaybah, via Ibn Uyaynah | yes |
| Uyaynah ibn Hisn: Umar "gave to us and enriched us, made us fear and made us godfearing" (two tellings) | Umar the firmer | al-Mada'ini; Ibn Shabba via Muhammad ibn Yahya | yes |
| al-Zuhri: Umar severe with Quraysh, Uthman gentle and generous to them (counted twice in the first coding) | Umar the firmer | al-Waqidi | no |
| **Ali to Uthman:** Umar "trod on the ear" of every governor he appointed; "you were weak and lenient with your kin" (ضعفت ورفقت على أقربائك) | Umar the firmer | al-Waqidi (al-Tabari 4/338 by the corpus page mark, which matches the print; to be read on the page in test 5) | no |
| Uthman at Makkah: "only my forbearance emboldened you; Umar did this to you and you did not cry out" | Umar the firmer, in Uthman's own word | al-Waqidi; two without chain | no |
| The written list of charges: he was the first to strike backs with the whip; the two before him used the dirra | Uthman the firmer, as a charge | pseudo-Ibn Qutaybah, no chain | no |
| The Catholicos: "a horn of iron, strong, severe", then a caliph who prefers his kin | Umar the firmer | Ibn A'tham, no chain | no |

- **Rule:** if more than the four turn up, the figure is restated. **It is restated:** manner is touched in 9 of the 80 comparisons, 7 distinct reports, against 35 on continuity.
- **What it shows.** The remembered contrast is there in the told record, in five reports, but they are few. Only two survive the strict count, and those two point in opposite directions: Uthman compels Muhammad ibn Talhah; Umar is feared by Uyaynah. **Ali's report links manner to the oversight of governors**, the one real difference the counts find (Umar went to his officials unasked). Its route is al-Waqidi, so the paper quotes it as told, never as established.

## What changes in the design

1. Part 2 of the claim (section 1 of the design note) changes from "precedent was his shield more often than his critics' weapon" to: "**everyone in the dispute, Uthman included, argued in Umar's name, and about as often for him as against him**".
2. "35 against 4" becomes "**35 on continuity, 9 touching manner (7 reports, 2 in the strict count)**".
3. Part 3 uses the paragraph counts: **5.8 to 1 in the law books against 1.6 to 1 in the histories (46% against 19%)**.
4. The like-for-like figure is given in all three counts, with the strict count's p 0.18 stated.
5. New material for the paper:
   - Uthman's own open comparisons with Umar (five), the strongest sign that the successor measured himself by the founder;
   - Ali's report, which ties the remembered manner to the oversight of governors.

Nothing else in the design is affected. The six tests' rules were not changed after the results were seen. Wherever a rule passed while the claim as worded did not, the claim was narrowed rather than kept.
