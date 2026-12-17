# The masking test of module R: rule (written 29 Nov 2026, before any masked reading)

Approved by the user on 29 Nov 2026 ("yes do steps 2 and 3 and 4"; step 4 is this test). This file is frozen: its SHA-256 is in `method/masking-test-rule.frozen`, and the runner starts no masked reader if the file no longer has it. Amendments are dated, written below the line at the end, and written before the codes they govern.

## 1. The question

The readers of module R knew which caliph each passage was about. A reader primed by the two reputations (Umar the firm, Uthman the lenient) would, if anything, code Umar's answers firmer and Uthman's gentler, and so make a difference between them. The full reading found no difference outside the officials. The test asks whether the readers' coding of the side of the answer (gentler, firmer, or neither) depends on their knowing which caliph it is.

## 2. The sample

- **The five batches already read twice unmasked:** R05, R06, R14, R22 and R31 (86 events; 134 paired encounters with the tellings joined). Masking them gives three readings of the same events: two unmasked, one masked.
- **Four more batches**, drawn by `random.Random(20261130).sample(sorted(B), 4)`, where `B` is the batches R04 to R35 other than the five above (R01 to R03 are left out because their first readings were made in the pilot and the trial, before the sheet was frozen). The draw is made by `method/scripts/make_masked_batches.py` after this file is frozen, and printed.
- **R05 is read first, alone, as a pilot of the tooling.** If the tooling works (the batch passes the check, every caliph field holds a token, the tokens map back), the other eight follow one at a time, unless the user allows more at once.
- Each batch is read once masked. No masked batch is read twice.

## 3. The masking

Each passage of each event is given to the reader with every form of the two caliphs' names replaced by a neutral token: **«الخليفة (س)»** for one caliph and **«الخليفة (ص)»** for the other. Which caliph gets which token is drawn for each event by `random.Random("20261130:" + event_id).random() < 0.5` (Umar gets «س» if true). The token never tells which caliph it stands for. Every event gets both tokens assigned, so a mention of the other caliph in an event is masked too, and an event that names both caliphs keeps the two apart.

**Forms replaced (Umar).**
- «عمر» as a word, not preceded by بن / ابن / بنت / ابنة / أبو / أبي / أبا / أم (with or without hamza), and either followed by «بن الخطاب» or not followed by «بن» at all. With «بن الخطاب» the whole «عمر بن الخطاب» is replaced. (This is the name rule of `thesis_b_test2.UMAR`, extended to بنت, ابنة and أبا, which mark another person in the same way.)
- «ابن الخطاب» (with alif), unless preceded by «زيد»; and «يا بن الخطاب».
- «أبو حفص», «أبا حفص», «أبي حفص».
- «الفاروق».

**Forms replaced (Uthman).**
- «عثمان» by the same rule, with «بن عفان».
- «ابن عفان» (with alif); «يا بن عفان».
- «ذو النورين», «ذا النورين», «ذي النورين».

**Proclitics.** A name with a joined و، ف، ب، ك or ل (alone or in a pair: وب، ول، فب، فل، وك) is replaced with the proclitic kept: «وعمر» → «والخليفة (س)», «بعمر» → «بالخليفة (س)», «لعمر» → «للخليفة (س)». «لعمر» is left alone when it is an oath: followed by «الله», «أبي», «أبيك», «أبيه» or by a joined letter («لعمري»).

**Left alone.** Every other name, among them Ibn Umar (عبد الله بن عمر), Hafsah bint Umar, Umar ibn Abd al-Aziz, Umar ibn Sa'd, Zayd ibn al-Khattab, Uthman ibn Hunayf, Uthman ibn Abi al-As, Uthman ibn Maz'un, Aban ibn Uthman, Abu Uthman al-Nahdi, عمرو, معمر, عمران; «أمير المؤمنين»; places; events; dates. **The test is of the names only. Other cues remain** (a son named, Abu Bakr named beside a token, a place, a governor, the siege), and the paper says so.

**Unit tests are required before any reading** (`method/scripts/test_masking.py`): each form above is replaced, each name left alone above is untouched, the proclitics come out right, the oath is untouched, and a passage that names both caliphs gets both tokens.

**Logged.** The number of replacements of each kind in each event (`analysis/focal/maskR/mask-log.csv`), and every event in which a caliph of the event is never masked because his name does not occur.

## 4. The reader

- The same lean, blind reader as the full reading: `claude -p`, Claude Sonnet 5.5, a session of its own in an empty folder outside the project, given the **frozen sheet unchanged** (`method/response-reading-instructions.md`, its hash checked) and the masked parts, and nothing else.
- The prompt adds one paragraph, the only change: the names of the two caliphs have been replaced by «الخليفة (س)» and «الخليفة (ص)»; which stands for which is not given and differs from event to event; in the field `caliph` write «س» or «ص» as the passage has it; code each encounter only from what the passages say.
- Quotations are checked against the **masked** passage.
- After the check, the caliph of each encounter is taken back from the token by the event's draw. The reader's own files are never changed; the restored lines are written to `analysis/focal/maskR/out/<batch>.jsonl` with the reader's token kept as `caliph_as_read`.

## 5. The comparisons and the decision rule

All comparisons use the encounters with the tellings of one exchange joined inside an event (`score_response_second.collapse`), leave out encounters marked `while_caliph` = `no`, and pair encounters across readings by `score_response_second.align`. The **side** of an answer is one of three: gentler (accepts and changes, explains or persuades, lets pass or pardons), firmer (rebukes, penalises or exiles, removes from office), apart (no response reported).

1. **Agreement.** On the five double-read batches, the agreement on the side between the masked reading and the first reading is set beside the agreement between the two unmasked readings of the same batches, computed by the same script in the same way (the full-run report gives 91%, 122 of 134 paired encounters). If the masked agreement is no more than 5 points lower, there is no sign that the names sway the side. If it is more than 5 points lower, the names may sway the side, and 2 and 3 say whether they move the comparison.
2. **The gap between the caliphs.** On all nine masked batches, the firm share of each caliph (firmer among the encounters on a side, all encounters of each reading in those events) in the first reading and in the masked reading; the change in the Umar–Uthman gap (masked gap minus first-reading gap); a bootstrap 95% interval over events (2,000 resamples, seed 20261130, percentile). If the interval excludes zero, the names move the comparison, and the direction is said.
3. **Direction.** Among paired encounters whose side changes between gentler and firmer, the changes in the stereotype direction once masked (Umar firmer → gentler; Uthman gentler → firmer) are counted against the reverse (Umar gentler → firmer; Uthman firmer → gentler), with a two-sided sign test. The same count between the two unmasked readings of the five batches is given beside it as the noise to expect.

Reported besides, as description: agreement on the kind of person, the matter and the response; the encounters found in each reading; the firm shares on paired encounters only.

The paper reports whatever comes out. Nothing in the full reading's tables is changed by this test.

## 6. Cost

About 3,100 tokens for every 1,000 Arabic characters. The nine batches are measured from the run logs and reported to the user.

---

Amendments (dated, each written before the codes it governs):
