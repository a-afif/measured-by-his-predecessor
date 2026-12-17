# Module S (the two collections of sound reports): the pilot

Run 28–29 Nov 2026. Readers: Claude Sonnet 5.5, each a separate agent given the instruction sheet, its batch file and the page images, and told to open nothing else. No person took part. Every run is in `run-log.csv`; the token figure there is the one the tool reports for each reader (the size of its working context when it finished).

**A limit of the pilot's readers.** They were agents of the working session, and such an agent is also handed the project's brief (`CLAUDE.md`), which describes the paper and its argument. They did not see each other's work, but they were not blind to what the paper hopes to show. The readers of the full reading are of the same kind (the user's choice). A blind check on twenty pages, by a reader given nothing but the sheet and the pages, is reported in `stage1-report.md`.

## 1. What was run

| Step | Pages | Form | Sheet | Tokens |
|---|---|---|---|---:|
| Contents of both books, transcribed (2 readers) | 34 | two half-page images a page | none (a list) | 405,945 |
| First reading of three batches (3 readers) | Umar 271–280; Uthman 119–128, 305–314 | two half-page images a page; reader ran the check | first draft | 516,460 |
| Second reading of the same batches, blind (3 readers) | the same | whole page 1,300 px (two batches) or half-pages (one); no self-check | first draft | 492,598 |
| Third reading of one batch | Uthman 305–314 | printed area only, 900 px | first draft | 136,458 |
| Reading of twenty of the pages in the form of the full run | Uthman 119–128 and 305–314 | printed area only, 1,000 px; one batch in two parts | second draft | 200,475 |
| **Pilot in all (10 runs)** | | | | **1,751,936** |

Outputs: `out/` (first readings), `out2/` (second), `out3/` (third and the twenty-page reading). Comparisons: `pilot-comparison.md` (first against second), and `method/scripts/compare_sound_three.py` for a third reading against the other two.

## 2. Do two readers agree? (first against second reading, first draft of the sheet, 85 reports)

| What is compared | Pairs | Agree | Kappa |
|---|---:|---:|---:|
| The report is an act of leading, or not | 85 | 98% | 0.94 |
| Which act (all pairs) | 85 | 87% | 0.84 |
| Which act (both say leading) | 59 | 85% | 0.82 |
| Caliph | 59 | 100% | |
| While caliph | 59 | 95% | |
| An objection is recorded | 59 | 93% | 0.74 |
| Tier, set by rule from the footnote each reader copied | 59 | 100% | 1.00 |
| Who the person is (both say responding) | 14 | 100% | |
| What the matter is | 14 | 100% | |
| The response | 14 | 79% | 0.71 |

The tier is never chosen by a reader: a rule (`method/scripts/sound_common.py`, 38 test sentences) sets it from the footnote sentences the reader copied. Agreement on the tier therefore shows that two readers copy the same judgement from the small print.

## 3. Does a smaller image or a longer batch change what is read?

- **Printed area only, 900 px (23 reports):** the same 23 reports; the act agrees with one of the two earlier readings in 22; the tier in 12 of 12; footnote copies 88–100% alike. One short last line of a footnote was missing, because the first cropping rule cut it off. The rule was replaced (it now keeps any row with ink and leaves a margin) and checked on all 613 pages a full reading could cover: no page loses print.
- **Twenty pages in one batch, 1,000 px (55 reports):** all 55 reports found, none logged from a tail page; the tier equals the earlier readings in 30 of 30; the act agrees with one of the two earlier readings in 51 of 55 and "leading or not" in 52 of 55. The four that differ are borderline reports, and three of them led to the last clarifications of the sheet (section 5).
- My own reading of one page of the Umar volume (printed p. 274, four reports, `analysis/sunni-anchors.md` Part 14, D1) gives the same gradings as both readers.

## 4. What the thirty pages hold (first reading; first draft of the sheet; not findings)

| Pages | Reports | Acts of leading | Tier 1 | Tier 2 | Tier 3 | Weak | None |
|---|---:|---:|---:|---:|---:|---:|---:|
| Umar 271–280 (governance) | 30 | 28 | 9 | 6 | 12 | 0 | 1 |
| Uthman 119–128 (administering the state) | 31 | 20 | 5 | 7 | 6 | 1 | 1 |
| Uthman 305–314 (the fitnah, first chapter) | 24 | 13 | 0 | 3 | 6 | 2 | 2 |

Tier 1: the footnote names al-Bukhari's or Muslim's Sahih. Tier 2: a scholar other than the compiler judges the chain sound or good. Tier 3: the compiler's own judgement. One known fault of the rule: report 704 of the Umar volume falls in tier 1 because its footnote names al-Bukhari (no. 4011), but that hadith holds only the appointment, not the penalty. Every line the paper uses is read again on the page and matched to its standard number (plan, task 3, step 7).

## 5. What the pilot changed in the sheet

Listed at the end of `method/sound-leading-instructions.md` (version 1.0, frozen 29 Nov 2026). In short: the form (one image a page, parts, short line for a report that is not an act); tail pages; report numbers; a sharper list of acts (the matter must reach the caliph for `responding`; an act named only in passing does not count); two values added because readers found no place for what they met (`declines` in the responses, `seeing to the people himself` in the acts); every objection kept, also one made away from the caliph; the tag `comparison`. No count by caliph had been drawn up when these were made.

Because the sheet changed, **the thirty pilot pages are read again with the frozen sheet in the full reading**, like every other page. The pilot readings stay as the record of the pilot.

## 6. What a reader costs (measured from the readers' own logs with `method/scripts/agent_usage.py`)

- Fixed context before any page is read: about 77,000 tokens (the tool's own instructions and the project brief), then about 20,000 for the sheet and the batch file.
- One page image (printed area, 1,000 px): about 2,050 tokens. Half-pages cost 4,450 a page, the whole page at 1,300 px 3,470.
- Output: about 1,100 tokens for a report that is an act, 500 for one that is not (before the short line was introduced). The Arabic copied from the page is what makes a line long.
- A twenty-page batch of dense pages ended at 199,000 tokens of context, at the edge of what a reader can hold. With this kind of reader a batch is therefore **fifteen dense pages** (about 170,000 tokens, 11,000 a page) or about twenty-five pages of the parts on law and worship, where most reports are not acts.
- The estimate given before the pilot (3,500 tokens a page, 2 to 3 million for the whole step) counted the page images and left out the fixed context each reader carries and the length of the output. It was wrong by a factor of about three.
- A reader with only the tools to read and write files carries far less fixed context. It cannot be defined as a new kind of agent inside a running session, but it can be started as a session of its own from the command line (`method/scripts/run_sound_reader.py`): about 1,000 tokens before the sheet instead of 77,000, and 107,000 at the end of a twenty-page batch instead of 200,000. Measured 29 Nov 2026 on the twenty pilot pages (the blind check). The reader's context window is one million tokens, so 200,000 is not a ceiling; five runs of the full reading ended a little above it.
