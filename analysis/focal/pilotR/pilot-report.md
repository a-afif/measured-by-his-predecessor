# Module R (how each caliph answered a person): the pilot

29 Nov 2026. Task 4 of `analysis/round4-leading-plan.md`, steps 1 and 2. The user's word: "Yes good continue", in answer to "run the pilot only, then show the result and the measured cost before any full run". **The full reading has not been started.**

Files: the sheet the pilot readers used, `sheet-v0.9.md`; the sheet as settled after it, `method/response-reading-instructions.md` (version 0.95); the two readings compared, `agreement.md`; yield and cost, `pilot-tables.md`; the readers' own lines, `raw/`; the checked and joined lines, `read1/`, `read2/`; the record of each run, `logs/`; the run log, `analysis/focal/run-log-R.csv`.

## 1. What module R is

It is the only test left of "two manners". Task 3 showed that the sound reports are too few on Uthman's side to compare the two men like for like. Module R reads what the tradition **tells**: every event in which a person puts something to the caliph (an objection, a criticism, a complaint, advice, a request) or in which a person's conduct is taken up before him, and what the caliph did or said in answer. Each such exchange is coded on three lists fixed beforehand: who the person is, what the matter is, what the caliph does. The two caliphs are then compared only inside one situation (kind of person by matter) in which each has at least eight exchanges.

It tests what is told. It cannot make a report sound.

## 2. What is read

**555 events, not the "about 300" of the plan.** Umar 267, Uthman 286, both 2; 962,678 Arabic characters; 35 batches. The rule was fixed before any reading and is written at the head of `method/scripts/response_common.py`: an event enters if an earlier coding or reading marked that a person puts something to the caliph or that an official's conduct comes before him.

| Marked by | Events | Umar | Uthman | both |
|---|---:|---:|---:|---:|
| first coding: the handling of a critic | 186 | 34 | 150 | 2 |
| first coding: a complaint heard | 166 | 98 | 67 | 1 |
| an act that drew an objection | 132 | 54 | 78 | 0 |
| an occasion of oversight of an official | 146 | 96 | 50 | 0 |
| the oversight reading: a critic, or a complaint against the caliph | 56 | 8 | 48 | 0 |
| advice not taken, or decided against | 58 | 40 | 18 | 0 |
| a request to advance made by another | 20 | 14 | 6 | 0 |
| **all (an event may be marked by several)** | **555** | **267** | **286** | **2** |

The plan named four of these (critic; objection; oversight; contrary advice): 458 events. Three were added: a complaint heard, the oversight reading's own flags, and a request to advance. They add 97 short events (Umar 60, Uthman 37; 11% of the text). Without them Uthman would be read mostly through dissent and Umar mostly through oversight, and requests and complaints, where the two can best be set side by side, would hardly be read.

Left out on purpose: a legal penalty on a subject with no one objecting (81 events of the oversight reading). It is not one of the situations the design compares.

A reader is given the Arabic and the row ids only. No event id, no label, no summary, no source, no transmitter. Each batch mixes the two caliphs.

## 3. The pilot

Three batches (R01 to R03: 47 events, Umar 25, Uthman 22; 87,285 characters), each read twice. The readers were Claude Sonnet 5.5, each a session of its own, started in an empty folder that held only the sheet and the batch. They had none of the project's notes and were not told that a pilot or a second reading was being run. Six runs, all sound at the first attempt.

**Agreement of the two readings** (`agreement.md`; tellings of one exchange joined, which is the unit the tables will count):

| Measure | Agreement |
|---|---|
| An event holds an encounter or not | 47 of 47 (100%) |
| Encounters found: reading 1, reading 2 | 67, 60 |
| Paired | 60 (90% of reading 1, all of reading 2) |
| The response (eight values) | 54 of 60 (90%), kappa 0.88 |
| The response in three groups (gentler, firmer, apart) | 54 of 60 (90%), kappa 0.84 |
| The matter | 53 of 60 (88%), kappa 0.85 |
| The kind of person | 50 of 60 (83%), kappa 0.78 |
| The situation (kind of person and matter together) | 45 of 60 (75%), kappa 0.72 |
| Fixed penalty or not; while caliph | 60 of 60 each |
| Per event, the response latest in the list | 43 of 47 (91%), kappa 0.90 |
| Arabic quotations found word for word | 133 of 134; the other differs by one added word |

39 of the 47 events (83%) hold an encounter, in both readings alike. Every source of the selection yields: between 67% and 100% of its events hold one.

**No count by caliph was drawn up, of responses or of anything else.** The pilot measures the reading, not the two men.

## 4. Where the readers differed, and what was settled

The response, the thing the paper needs, was read alike in nine cases of ten. The weak point is the situation, and within it the kind of person.

| What the readers split on | Cases | Settled in version 0.95 |
|---|---:|---|
| A Companion who asks for something or offers help: "a Companion" or "a petitioner"? Men who came against the caliph and make a demand: "a petitioner" or "other"? | 6 of the 10 differences on the kind of person | List B now says who the person is, not what he does in the exchange |
| People ask that their governor be replaced: a request of theirs, or a complaint about him? | 1 exchange, three codes | It is a complaint about him; the official is the person |
| An official sends on his men's request; a spokesman speaks for a group | 2 | The official is the person; a spokesman belongs to his group |
| Unasked advice or a suggestion; an official's own refusal; an apology; a man reported for speaking or working against the caliph or his governor | 6 of the 7 differences on the matter | Each is given its place in list C |
| A sharp answer: an explanation or a rebuke? Questioning or an oath alone? | 3 of the 6 differences on the response | A rebuke needs blame of the person or a threat; questioning alone is "no response reported" |
| The caliph takes up an official's wealth on his own knowledge: an encounter or not? | 1, doubted by both readers | It is an encounter; a removal with no fault named is not |
| One reader wrote an encounter the other did not: a person the passage gives one line (3), or one exchange cut in two (4) | 7 encounters | Every person who puts something to the caliph is logged; exchanges cut differently are joined by occasion before anything is counted |

Three differences are in the passages themselves and no rule mends them: a pronoun that can be read two ways (who struck whom), a passage that breaks off, and a request whose wording is not given.

The sheet stays a draft (0.95) until it has been tried: the kind of person was the weak point, and the mended definition has not yet been read by anyone.

## 5. Cost, measured

| | Tokens |
|---|---:|
| The pilot, six runs | 540,511 |
| For 1,000 Arabic characters | 3,096 |
| For one event | 5,750 |

A run's tokens are what the reader held at the end (everything it was sent, counted once) plus what it wrote; this is the measure used for task 3. List price of the six runs: 3.34 US dollars.

**The full reading, scaled from these runs** (every batch once, a fifth of the batches a second time):

| What is read | Events | Tokens, about |
|---|---:|---:|
| **Everything selected (recommended)** | 555 | **3.6 to 3.8 million** |
| Only the four sources the plan named | 458 | 3.2 million |
| Everything, with a tenth read twice instead of a fifth | 555 | 3.3 to 3.5 million |

The design guessed 1.5 to 2 million for about 300 events. The cost of an event is as guessed; there are 555 events, not 300. With the pilot, task 4 would come to about 4.1 to 4.3 million, and the project to about 67 million.

The three pilot batches are read again in the full reading, because the sheet has changed.

## 6. What would happen on a yes

1. **Try the settled sheet:** batches R02 and R03 read twice under version 0.95 (four runs, about 0.27 million, counted inside the figures above). If the kind of person now agrees no worse than before and no new kind of case appears, the sheet is frozen as version 1.0 and these four runs stand as readings of the full run. If not, stop and report.
2. **The other 33 batches** once, five readers at a time; five of them, drawn by a seed written down beforehand, a second time. With R02 and R03 that makes seven batches read twice, a fifth.
3. Agreement per field; the tellings of one exchange joined across events by a rule written before any count; the three ways of counting (all; without Sayf; strict) taken at the encounter.
4. The sheet for the two authors' blind sample (60 encounters).
5. Then, and only then, the table by caliph: response within each situation, "too few to compare" where either has fewer than eight.

## 7. Limits to keep in view

- 47 events is a small pilot. The agreement figures have wide margins.
- Both readings are by one model. Agreement between them shows that the sheet can be applied the same way twice; it does not show that the codes are right. The authors' blind sample is the check on that.
- Readers know the famous episodes. The sheet forbids using that knowledge, and every quotation is checked against the passage, but it cannot be ruled out.
- The rule "if he does two things, take the later in the list" keeps the firmer of two answers. It is the rule of the frozen sheet of task 3 and applies to both caliphs alike; the summary names the other answer.
- Module R reads what is told. Each count will be given three ways, and the paper says which layer it is.
