# Module R, the full reading: how each caliph answered a person (task 4)

Written 29 Nov 2026. The user's word for this run: "Yes do all" (29 Nov 2026), in answer to the question whether to run the full reading and with which option. The pilot before it is in `analysis/focal/pilotR/pilot-report.md`. The result is in `analysis/response-counts.md`; this file is the record of how it was reached.

## 1. In short

- **Read:** 555 events (Umar 267, Uthman 286, both 2), 962,678 Arabic characters, in 35 batches. Every batch once, seven of them twice. 42 runs, all sound at the first attempt.
- **Found:** 469 events hold an encounter; 899 encounters. Of their 899 Arabic quotations, 891 stand word for word in the passage, 8 differ by a word, none was not found.
- **Agreement of two blind readings** on five batches the sheet had never seen (86 events, 134 paired encounters): the side of the response 91%, the response 86%, the kind of person 89%, the matter 93%, an encounter or not 98%.
- **Joined:** 899 encounters, 872 entries after joining inside an event, 632 exchanges after two blind joining readings, 595 cases after two blind case readings: Umar 281, Uthman 314.
- **The answer:** like for like, the two answered people alike. The one steady difference is with officials accused of a fault, and it comes from Umar taking up his officials' conduct unasked (28 cases against 3), not from how a complaint was answered. The largest difference is in what each faced: a person faults the caliph himself in 8 of Umar's cases and 82 of Uthman's. Details and limits: the head of `analysis/response-counts.md`.
- **Cost:** 4,663,472 tokens since the go-ahead (the reading 3,820,963; the joining into exchanges and cases 842,509), 5,203,983 with the pilot. The estimate shown beforehand was 3.6 to 3.8 million and covered the reading only: the joining by blind readers was not in it.
- **Still owed by the authors:** the two coding sheets in `evidence/author-sample/` (60 cases each).

## 2. The order of work, as it was shown before the go-ahead and as it went

| Step shown beforehand (pilot report, section 6) | What was done |
|---|---|
| 1. Try the settled sheet on R02 and R03, each read twice; freeze if it holds, stop if not | Done. It held (section 3). One sentence was made plain, and the sheet frozen as version 1.0 |
| 2. The other 33 batches once; five drawn by a seed written down beforehand a second time | Done. Seed 20261129; drawn R05, R06, R14, R22, R31 |
| 3. Agreement; tellings joined across events by a rule written before any count; three ways of counting at the encounter | Done (sections 4 to 6). The joining needed more than was foreseen: a tightened sheet, a stronger model, and a second pass for cases |
| 4. The sheet for the authors' blind sample | Done: `evidence/author-sample/` (section 7) |
| 5. Then the table by caliph | Done: `analysis/response-counts.md` (section 8) |

## 3. The trial and the freeze

R02 and R03 were each read twice under version 0.95 (four runs, 307,882 tokens). On those batches, with the tellings joined:

| | First draft (0.9), pilot | Settled sheet (0.95), trial |
|---|---|---|
| Kind of person | 29 of 36 (81%) | 38 of 41 (93%) |
| Matter | 30 of 36 (83%) | 38 of 41 (93%) |
| The two together | 24 of 36 (67%) | 36 of 41 (88%) |
| Response | 32 of 36 (89%) | 36 of 41 (88%) |
| Response in three groups | 32 of 36 (89%) | 37 of 41 (90%) |
| An encounter or not | 34 of 34 | 33 of 34 |

The condition set beforehand was met, and the sheet was frozen as **version 1.0** (`method/response-reading-instructions.md`; its SHA-256 is in `method/response-reading-instructions.frozen`, and the runner starts no reader if the sheet has changed). The one difference between the sheet as tried and the frozen sheet: advice the caliph asked for is not an encounter, whether he follows it or not, unless it is advice against something he has done or has said he intends. Three readings of four had already read it so in the one event concerned. The first readings of R02 and R03 follow the sentence and stand as readings of record.

## 4. The full reading

- 38 further runs, five readers at a time, each a session of its own (`claude -p`, Claude Sonnet 5.5) in an empty folder holding the sheet and its batch and nothing else: no event id, no label, no source, no note of this project.
- Run log: `analysis/focal/run-log-R.csv`. Tables of what was read and found, the yield by what marked an event, and the cost of each run: `analysis/focal/runR/full-tables.md`. The readers' closing notes and all 477 cautions: `analysis/focal/runR/readers-notes.md`.
- In 42 runs two readers said the sheet did not cover a case: offers of help to a besieged caliph (list C places an offer to act under "a measure of the caliph"), and an order to retract from the pulpit (coded as a rebuke). No other gap was reported.

**Agreement** (`agreement-drawn.md`, `agreement-all-seven.md`, `trial-agreement.md`), with the tellings of one exchange joined:

| | Five drawn batches (the sheet never saw them) | All seven batches read twice |
|---|---|---|
| Events read twice | 86 | 120 |
| An event holds an encounter or not | 84 of 86 (98%), kappa 0.91 | 117 of 120 (98%), kappa 0.90 |
| Encounters found, reading 1 and reading 2 | 140 and 142 | 181 and 189 |
| Paired | 134 | 175 |
| Kind of person | 119 of 134 (89%), kappa 0.86 | 157 of 175 (90%), kappa 0.87 |
| Matter | 125 of 134 (93%), kappa 0.91 | 163 of 175 (93%), kappa 0.91 |
| The two together | 113 of 134 (84%), kappa 0.83 | 149 of 175 (85%), kappa 0.84 |
| Response | 115 of 134 (86%), kappa 0.83 | 151 of 175 (86%), kappa 0.84 |
| Response in three groups | 122 of 134 (91%), kappa 0.85 | 159 of 175 (91%), kappa 0.85 |

The first reading is the reading of record; the second readings measure agreement and change no code.

## 5. Found in my own rules before any count, and mended

Each of these was written into `method/response-occasions-rule.md` with its date and reason before the tables were run.

1. **Joining inside an event was too loose.** A name word in common had been enough, which joined a man with the bystanders who spoke about him. A script now joins two encounters of one event only if the caliph, the key, the kind of matter and the person's name are the same.
2. **The firmest telling alone would favour neither man fairly.** The two records differ in how often one exchange is told, so a rule that takes the firmest telling gives a much-told exchange more chances of being coded firm. Every table is drawn up by the firmest telling and again by the gentlest, and a difference is reported as holding only if its direction is the same in both.
3. **The siege has no like in Umar's reign.** One count more leaves out the 88 events dated to year 35.
4. **What the floor of eight counts** (occasions on one of the two sides), the margins, and the fixed penalty were made exact.

## 6. The joining

**Into exchanges (module J; `method/response-join-instructions.md`, version 1.1; `analysis/focal/join/`).** Whether two entries in different events tell one exchange was not judged by the lead. Readers that had only a short sheet and the list judged it. Three try-outs on a short list from the unfinished reading came first:

| Try-out | Model | Sheet | Result |
|---|---|---|---|
| 1 | Claude Sonnet 5.5 | 1.0 | 10 groups; 4 joined different persons of one episode; 1 joined two occasions of one man |
| 2 | Claude Sonnet 5.5 | 1.1 (one person, one matter, one occasion; the person first) | 8 groups; no such join of persons; the two occasions of one man still joined |
| 3 | Claude Opus 5.5 | 1.1 | 6 groups; neither fault |

So the joining readings were made by Claude Opus 5.5, two for each list, blind to each other.

| List | Entries | Groups, reading 1 and 2 | Pairs, reading 1 and 2 | Pairs both made | Of the pairs either made |
|---|---|---|---|---|---|
| Umar | 375 | 53 and 51 | 132 and 130 | 128 | 96% |
| Uthman | 497 | 102 and 94 | 265 and 275 | 241 | 81% |
| Both | 872 | | 397 and 405 | 369 | 85% |

**Into cases (module K; `method/response-case-instructions.md`; `analysis/focal/join/case/`).** The joining readings join tellings of one exchange and, as their sheet asks, leave the stages of one case apart. One governor's trial for drinking, told in twelve events, still stood in nine exchanges: the letter from his province, the hearing of the witnesses, the penalty. The oversight reading of the old paper had counted it once. A second blind pass therefore joins exchanges into cases: one person, one matter, one proceeding.

| List | Exchanges | Groups, reading 1 and 2 | Pairs, reading 1 and 2 | Pairs both made | Of the pairs either made |
|---|---|---|---|---|---|
| Umar | 293 | 14 and 14 | 14 and 16 | 12 | 67% |
| Uthman | 339 | 20 and 21 | 74 and 95 | 69 | 69% |
| Both | 632 | | 88 and 111 | 81 | 69% |

Cases: 595 by the first case reading, 599 with only the pairs both made, 579 with every pair either made. Pairs or merges not applied because they would join two entries of one event that the first reader wrote apart as two kinds of matter: 2 and 2 (exchanges), 6 (cases).

The case readings agree less well than the others (69% of pairs). The tables are therefore given at both levels and under every joining, and the results in section 8 are the same in all of them. Report: `analysis/focal/join/join-report.md`.

## 7. The authors' sample

`evidence/author-sample/coding-sheet-author-1.xlsx` and `coding-sheet-author-2.xlsx`: the same 60 cases (30 for each caliph) in two different orders; seed 20261129, written down before the draw. Each case gives the caliph, the person and the Arabic passages (74,324 characters in all; the middle case has about 950), with drop-down lists for the three codes, and the first tab carries the frozen sheet's definitions word for word. The frame is 807 of the 899 tellings (left out: 72 where another encounter of the same person stands in the same passage, 20 with passages over 6,000 characters). The reading's code for the response played no part in the draw. The key is in `evidence/author-sample/key/` and is not to be opened before both sheets are filled. `method/scripts/score_author_sample.py` then compares the two authors with each other and each with the reading.

## 8. The tables

`analysis/response-counts.md` (the reading at its head; then every table) and `analysis/response-counts.json`. Fifty-four counts: nine joinings (exchanges under four joinings and without the siege year; cases under three and without the siege year), three ways of counting (all; without Sayf; strict), two tellings (the firmest; the gentlest). `analysis/response-cell-detail.md` holds the closer look at four situations, made after the tables were seen and marked exploratory.

By case, all that is told, by the firmest telling (firm answers of the answers on the two sides):

| | Umar | Uthman | |
|---|---|---|---|
| All situations | 100 of 248 (40%) | 94 of 245 (38%) | p 0.7 |
| An official accused of a fault | 44 of 54 (81%) | 13 of 24 (54%) | p 0.025; Umar higher in all 54 counts; strict 87% and 64%, p 0.09 |
| of which: brought by someone else | 16 of 26 (62%) | 11 of 21 (52%) | p 0.6 (exploratory) |
| of which: not brought by someone else | 28 of 28 | 2 of 3 | (exploratory) |
| A Companion who objects to or advises on a measure | 6 of 39 (15%) | 10 of 43 (23%) | p 0.4; Uthman higher in all 54 counts, clear in none |
| A criticism of the caliph himself | 0 of 7 | 34 of 68 (50%) | too few to compare: 8 cases against 82 |

## 9. What it took

| | Runs | Tokens | List price, USD |
|---|---|---|---|
| Pilot (shown before the go-ahead) | 6 | 540,511 | 3.34 |
| The reading: 35 batches once, 7 twice (Sonnet 5.5) | 42 | 3,820,963 | 23.64 |
| Joining into exchanges: three try-outs and four readings (Opus 5.5; two try-outs Sonnet 5.5) | 7 | 533,824 | 5.02 |
| Joining into cases: one try-out and four readings (Opus 5.5) | 5 | 308,685 | 3.14 |
| **Task 4 in all** | **60** | **5,203,983** | **about 35** |

Tokens of a run: what the reader held at the end plus what it wrote, as in task 3. The estimate shown before the go-ahead (3.6 to 3.8 million) was for the reading, which took 3.82 million. The joining by blind readers was decided afterwards and cost 0.84 million more. Running total of the project: about 68.2 million.

## 10. The tools

All in `method/scripts/`, tested by `python -I method/scripts/test_response.py` (220 cases, the last group an end-to-end run of every tool on a made-up reading).

| Tool | What it does |
|---|---|
| `run_response_queue.py`, `run_response_reader.py`, `finish_response_batch.py`, `validate_response.py` | run the readers five at a time, check, join the parts, log |
| `draw_response_second.py` | draws the batches read twice, by seed |
| `score_response_second.py` | compares two readings |
| `response_occasions.py`, `ways.py` | tellings, entries, exchanges, cases; the three ways of counting |
| `make_join_lists.py`, `make_case_lists.py`, `run_join_reader.py`, `response_join.py`, `score_join.py` | the two blind joining passes |
| `make_author_sample.py`, `score_author_sample.py` | the authors' sheets and their scoring |
| `response_tables.py` (`--check` prints nothing split by caliph), `response_cell_detail.py` | the tables; the closer look |
| `response_pilot_tables.py`, `collect_response_notes.py`, `show_response_item.py` | what was read and what it cost; the readers' notes; one item with every reading of it |

To build everything again from the readings: `make_join_lists.py .`; `make_case_lists.py .`; `score_join.py . analysis/focal/join/join-report.md`; `response_tables.py .`; `response_cell_detail.py . analysis/response-cell-detail.md`.
