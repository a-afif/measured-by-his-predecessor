# Module S, stage 2 of the full reading, and the joining into occasions

29 Nov 2026. This completes the reading of the two collections of sound reports and records how reports were joined
into occasions. Stage 1 is in `stage1-report.md`; the pilot in `pilot-report.md`. Sheet: `method/sound-leading-instructions.md`,
version 1.0, frozen. Nothing here is a finding until the reports the paper uses have been read again on the page
(plan, task 3, step 7).

**Step 7 is done (29 Nov 2026, later): see `step7-report.md`.** The counts in sections 5 and 6 below are those of the
first build. The reading on the page moved twelve occasions and mended the faults listed in section 7; the counts
that now stand are in `step7-report.md` and `counts-occasions.md` (tiers 1 and 2: Umar 173, Uthman 38).

## 1. What was run

The user, 29 Nov 2026: "Continue with your recommendations. Approved" (the recommendation was to read stage 2 with
the leaner reader, then join the reports into occasions, then read on the page every report the paper will quote).

| | batches | pages | tokens | seconds |
|---|---:|---:|---:|---:|
| First readings (U10–U16, T10–T12) | 10 | 234 | 1,007,553 | 2,819 |
| Second readings (T10, U13; drawn by seed 20261129, one in five) | 2 | 48 | 203,300 | 569 |
| **Stage 2** | 12 runs | | **1,210,853** | |

- Tokens are counted as before: what stands in the reader's context at its end. The readers also wrote 513,000
  tokens of output and re-read 3.3 million from cache. At list price the twelve runs come to about 10 US dollars.
- Stage 1 was 4,044,342 tokens for 379 pages; stage 2 is 1,210,853 for 234. Step 3 as a whole, with the pilot and the
  blind check: **7,114,047** tokens in 45 runs (`run-log.csv`).
- Five readers ran at a time. No reader was denied a tool; none ended in an error.

## 2. The readers of stage 2 are not the readers of stage 1

- **Stage 1:** agents of the working session (Claude Sonnet 5.5). Such an agent is handed the project's notes, so it
  was not blind to what the paper hopes to show.
- **Stage 2:** the same model started as a session of its own (`method/scripts/run_sound_reader.py`), with nothing
  but the sheet, its batch file, and the tools to read and write. It is blind to the paper.
- A blind reader had already read twenty stage-1 pages (`agreement-blind-check.md`): the same tier in 27 of 27, the
  same answer to "an act or not" in 91%, the same act in 85%.
- The method section must say all three things.

## 3. Agreement between the two readings (stage 2, 136 reports of batches T10 and U13)

| Field | Pairs | Agree | Share | Kappa |
|---|---:|---:|---:|---:|
| an act of leading or not | 136 | 133 | 98% | 0.95 |
| which act (all pairs) | 136 | 129 | 95% | 0.91 |
| which act (both say an act) | 52 | 48 | 92% | 0.89 |
| while caliph | 52 | 50 | 96% | 0.81 |
| an objection recorded | 52 | 52 | 100% | 1.00 |
| tier, by rule from what each copied | 52 | 50 | 96% | 0.94 |
| who the person is | 19 | 17 | 89% | 0.75 |
| what the matter is | 19 | 16 | 84% | 0.71 |
| the response | 19 | 17 | 89% | 0.86 |

Every report was found by both readers. The full list of differences is in `agreement-stage2.md`. Stage 1, for
comparison (146 reports): act or not 93%, which act 84%, tier 99%, the response 82%.

## 4. The whole reading, counted by report

613 pages; **1,485 reports** (Umar volume 1,014, Uthman volume 471); **695 acts of leading** (Umar 532, Uthman 163);
17 objections made away from the caliph; 20 reports tagged as a comparison. Stage 2 added 709 reports and 258 acts
(Umar 221, Uthman 37): the parts on worship and law hold many of Umar's instructions and measures and few of Uthman's.

| Acts by tier | 1 | 2 | 3 | weak | none | all |
|---|---:|---:|---:|---:|---:|---:|
| Umar | 87 | 134 | 249 | 18 | 44 | 532 |
| Uthman | 26 | 35 | 71 | 10 | 21 | 163 |

Full tables: `counts-read1.md`. Table: `evidence/sound-leading.csv` (one line per report; the column `stage` says
which stage read it).

## 5. Reports joined into occasions

**Rule:** `method/sound-occasions-rule.md`, written before any count by occasion. Two relations: `same` (one
happening, one occasion) and `about` (an exchange with an objector, or an objection made away from the caliph, linked
to the decision it concerns; two occasions).

**How it was done.**
1. The script joined reports that one reader, in one batch, had given the same key (56 groups); the lead read every
   group and took six reports out again (`occasion-key-splits.csv`).
2. The script listed pairs alike in source reference, Arabic quotation or summary. The lead read every pair at a
   likeness of 0.30 or more and wrote down a decision for each. A wider list (0.22 or more, 198 pairs of occasions)
   was read once for joins; from it only the joins and the closer calls were written down.
3. The lead read the whole list of occasions of each caliph once, in the order of the books; six more joins and one
   link came from that reading.
4. Result: **133 pairs judged one happening, 12 links, 96 pairs looked at and kept apart**, each with its reason
   (`occasion-joins.csv`, `occasion-not-joined.csv`).

**Result.** 712 reports enter (695 acts, 17 objections away). They make **515 occasions: 506 acts of leading (Umar
402, Uthman 104) and 9 objections made away from the caliph**. 139 occasions are told by more than one report, the
most by eight. Table: `evidence/sound-occasions.csv`; counts: `counts-occasions.md`.

| Occasions by best tier | 1 | 2 | 3 | weak | none | all |
|---|---:|---:|---:|---:|---:|---:|
| Umar | 62 | 112 | 186 | 15 | 27 | 402 |
| Uthman | 15 | 23 | 44 | 9 | 13 | 104 |

| Occasions in tiers 1 and 2, by act | Umar | Uthman |
|---|---:|---:|
| responding to a person | 78 | 21 |
| instructing | 34 | 6 |
| deciding a public measure | 25 | 3 |
| giving or withholding | 10 | 2 |
| a saying about leading | 10 | 3 |
| appointing or removing | 9 | 1 |
| consulting | 6 | 1 |
| seeing to the people himself | 2 | 1 |
| **all** | **174** | **38** |

| Responses in tiers 1 and 2, fixed penalties left out | accepts and changes | explains or persuades | lets pass or pardons | declines | rebukes | penalises or exiles | removes from office | no response reported | all |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Umar | 15 | 28 | 5 | 1 | 14 | 4 | 0 | 2 | 69 |
| Uthman | 1 | 11 | 2 | 2 | 2 | 0 | 0 | 2 | 20 |

## 6. What these counts can and cannot carry

- **The established layer is thin on Uthman's side: 38 occasions in tiers 1 and 2 against 174.** Per year of rule
  that is about 3 against about 17. The compiler says the same of his own material (Uthman volume, p. 8).
- **Like for like the sound reports cannot compare the two.** No cell (who the person is by what the matter is) has
  eight occasions for each caliph in tiers 1 and 2. In all tiers one cell has (`other / other`: 42 and 11), and it is
  the cell that says least about leading.
- Pooled, the two look alike in the gentler responses (accepts, explains or lets pass: 48 of 69 and 14 of 20, 70%
  each) and differ in rebukes and penalties (18 of 69 against 2 of 20). **This pooled figure is not like for like**
  and most of Umar's rebukes are in `other / other`. It is a description of two unequal records, not a finding.
- An objection is recorded for 10 of Umar's 96 occasions in tiers 1 and 2 that are not responses, and for 2 of
  Uthman's 17. In what is told, an objection is reported for 34% of Umar's acts and 67% of Uthman's among five kinds
  of act (`analysis/leading-counts.md`); the two measures are not built alike, and seventeen is too few to say that
  the gap closes. What can be said: the sound layer does not show that gap.
- The codes are the readers'. The response is the least sure field (agreement 82% and 89%).

## 7. Faults known, and reports to read on the page first

- **Form.** Misprinted report numbers are put right from `report-corrections.csv` (five so far), with the reason.
  Numbers printed with a letter beside them (an added report) are written `N+`.
- **One report, two verdicts.** The report of Khalid's removal (Ibn Abi Shaybah no. 33841) is "its men are
  trustworthy" in the Umar volume (no. 652) and "its chain is good" in the Uthman volume (no. 431). The occasion takes
  the better. Read both notes before use.
- **Tier too high by the rule:** Umar no. 704 (Qudamah): the footnote names al-Bukhari for the appointment only.
  Umar no. 799 (the sleeves of Utbah ibn Farqad) is tier 1 by rule; check what its footnote names.
- **Tier too low by the rule:** Umar no. 1054 is the long report of his death; its footnote stood beyond the pages
  of the batch, so it has tier `none`.
- **Codes to settle on the page:** Umar nos. 663 and 705 (the people of Kufa and Sa'd: the report also tells his
  removal, and the reader wrote "lets pass or pardons"); Uthman nos. 367 to 369 (Abu Dharr: the person is filed as
  an official because the complaint came from Mu'awiyah).
- **Left out by a reader, to look at:** Uthman no. 259. Its footnote tells that Uthman blamed Abd Allah ibn Amir for
  entering the state of pilgrimage from Khurasan; the body does not, and the reader logged it as not an act.
- **Sayings:** Umar no. 977 ("strong without harshness, gentle without weakness") is tier 2 by rule. Al Isa (2002,
  2/582) judges that saying weak. Read the footnote before any use. Umar no. 759 holds his answer to Abd al-Rahman
  ibn Awf ("I was gentle with the people until I feared God for my gentleness").
- **Present and sound, to be reported whatever it does to the argument:** Uthman no. 131 (Usamah's word that he had
  spoken to Uthman in private), no. 226 (Ibn Mas'ud on the four units of prayer at Mina), nos. 246 to 248 (Ali and
  the joining of the Umrah to the Hajj), nos. 129 and 130 (Ali's book on alms).

## 8. What is not read

The parts before each caliphate (Umar volume pp. 1–72; Uthman volume pp. 1–99), the Uthman volume's chapters on what
others said after his death (pp. 366–390), and the end matter of both. Everything from each accession to each death
is read.
