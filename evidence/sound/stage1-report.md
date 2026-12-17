# Module S, stage 1: the full reading (29 Nov 2026)

The two collections of sound reports were read from each caliph's accession to his death, in the parts on rule and on people (`page-plan.csv`, stage 1): 379 printed pages, Umar volume 183, Uthman volume 196. Sheet: `method/sound-leading-instructions.md`, version 1.0, frozen. No person took part. Every run is in `run-log.csv`.

## 1. What was run

| | Batches | Pages | Tokens |
|---|---:|---:|---:|
| First reading (`read1/`), batches U01–U09 and T01–T09 | 18 | 379 | 3,299,517 |
| Second reading (`read2/`) of four batches drawn by seed 20261129 (`second-reading-stage1.json`: T01, T03, U01, U05) | 4 | 86 | 744,825 |
| **Stage 1** | 22 | | **4,044,342** |
| Blind check (`blind-check/`): twenty pages by a reader given only the sheet | 1 | 20 | 106,916 |
| Pilot (`pilot-report.md`) | 10 | | 1,751,936 |
| **Step 3 in all** | 33 | | **5,903,194** |

- **The readers.** Claude Sonnet 5.5. For the first and second readings each reader was an agent of the working session (the user's choice, 29 Nov 2026: "Use the normal one"), 21 or 22 pages a batch, never more than five at a time. Such an agent is told to open nothing but the sheet, its batch file and the page images, but the session also hands it the project's brief, so **these readers were not blind to what the paper hopes to show**. A second reader was never told that a first reading existed.
- **The blind check** answers that limit on twenty pages: one reader started as a session of its own (`method/scripts/run_sound_reader.py`), with no brief, no project notes and only the tools to read and write files. It is not part of the first reading.
- The token figure is the one the tool reports for each reader: its working context when it finished.

## 2. Do the readers agree?

First against second reading, frozen sheet, 146 reports (`agreement-stage1.md`):

| What is compared | Pairs | Agree | Kappa |
|---|---:|---:|---:|
| The report is an act of leading, or not | 146 | 93% | 0.85 |
| Which act (all pairs) | 146 | 84% | 0.79 |
| Which act (both say leading) | 88 | 84% | 0.80 |
| Caliph | 88 | 100% | 1.00 |
| While caliph | 88 | 93% | 0.59 |
| An objection is recorded | 88 | 99% | 0.95 |
| Tier, set by rule from the footnote each reader copied | 88 | 99% | 0.98 |
| Who the person is (both say responding) | 28 | 75% | 0.64 |
| What the matter is | 28 | 93% | 0.90 |
| The response | 28 | 82% | 0.76 |

Blind check against the first reading of the same 54 reports (`agreement-blind-check.md`): an act or not 91% (kappa 0.81); which act 85% (0.80); tier 27 of 27; who the person is 9 of 9; the matter 9 of 9; the response 8 of 9. **A reader that knows nothing of the paper agrees with the session's readers about as closely as they agree with each other.**

What this means for use: the tier and the record of an objection are firm. The act is firm at the level of "leading or not" and fair at the level of which act. The response and the kind of person rest on few pairs and are the weakest fields; any count of responses must be given with that said, and the reports the paper quotes are read again on the page.

## 3. What was logged (first reading; counts of reports, not of occasions, and not findings)

`evidence/sound-leading.csv` (one line per report, with the tier by rule) and `counts-read1.md`, both made by `method/scripts/build_sound_table.py . U,T`.

- Reports logged: 776 (Umar volume 482, Uthman volume 294). Acts of leading: 437 (Umar 311, Uthman 126). Objections made away from the caliph: 12. Reports tagged as a comparison: 19.
- Acts by tier: Umar 51 in the two Sahihs, 77 judged sound or good by a named scholar, 143 on the compiler's own judgement, 10 weak, 30 with no verdict. Uthman 20, 27, 54, 9 and 16.
- Responses to a person: Umar 133 (22 of them a fixed penalty), of which 61 in tiers 1 and 2; Uthman 66 (8 a fixed penalty), of which 25 in tiers 1 and 2.
- **Like for like the established layer is thin.** With the design's floor of eight cases for each caliph in a cell (who the person is × what the matter is), no cell of tiers 1 and 2 can be compared, and in all tiers only two loosely defined ones can. The comparison of manner therefore cannot rest on the sound reports alone; they can say what each man is soundly reported to have done, case by case.

## 4. Known faults and loose ends

- **A count is of reports.** Several reports can tell one happening (the readers' `occasion_key` joins some). Occasions are joined before anything is counted for the paper.
- **Three kinds of line record one thing, an objection:** a response to a person; an act with `objection_recorded` yes; a report that is not an act but records an objection made away from the caliph. Readers differ on which of the three a borderline report is (how a measure was received; a critic to whom no answer is reported). They agree that an objection is recorded (99%).
- **Cases at law.** The sheet does not say how to treat a case that comes before the caliph as judge. Most readers took a penal case as a response with the tag `fixed penalty` and a private dispute as not an act; one reader took general rules of private law as public measures. Fixed penalties are counted apart.
- **Unnumbered passages** of the compiler were logged by some readers and not by others; they carry no grading and fall in tier `none`. One was numbered `238+` after its page, not after the report before it (Uthman volume, p. 238; it follows no. 356).
- The Umar volume prints the number 690 twice; the second was logged as 691 (there is no printed 691). No. 799 is printed twice, the second time with a letter in brackets; it is logged as `799+`.
- **Report 704 of the Umar volume** is in tier 1 by rule because its footnote names al-Bukhari (no. 4011), but that hadith holds only the appointment, not the penalty. Every tier-1 line the paper uses is matched to its standard number (plan, task 3, step 7).
- Two reports worth reading on the page before anything else: Umar volume no. 977 (the saying "strong without harshness, gentle without weakness", which `analysis/sunni-anchors.md` Part 14 holds to be told, not established, as a saying of Umar) and no. 761 (his prayer to be softened, strengthened and made generous).
- Slips of form put right by the checker, and listed by it: occasion keys with apostrophes, a list value without its article, an empty objection field on a comparison line, repeated numbers of unnumbered passages.

## 5. Not read

Stage 2 (`page-plan.csv`): the parts on knowledge, worship and law, 234 pages (Umar 164, with about 520 reports; Uthman 70, with about 180). The table of contents shows acts of leading there too (the further call on Friday, the prayer at Mina, the night prayer in Ramadan, the pasture under zakat, letters to governors on matters of law).
