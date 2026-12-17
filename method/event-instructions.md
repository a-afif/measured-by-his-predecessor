# Instructions for the three post-extraction jobs

Version 1, 15 Nov 2026. All three jobs work from the census rows (English paraphrases of early Arabic reports about the caliphs Umar ibn al-Khattab, r. 13–23 AH, and Uthman ibn Affan, r. 23–35 AH). Field definitions are in `method/extraction-instructions.md`.

**Rules common to all three**

- Work only from the input file. Add nothing from memory: no dates, names, kinship, causes or outcomes that the rows do not state. If the rows do not say it, leave the field empty or write "not stated".
- The paraphrases were machine-written and about one in twenty contains an error. If two rows on the same event contradict each other, record the contradiction; do not silently choose.
- Write neutrally. Use "reports say" and "according to …". No praise or blame. No statement that a caliph intended, planned or monitored something unless a row says so.
- Output is JSON Lines, UTF-8, one object per line, nothing else. Do not create or change any other file.

## Job 1: fix rows judged wrong

Each input line has `id`, `arabic_text`, the `paraphrase` and `recorded` fields, and `checker_notes` explaining what a checker found wrong. Read the Arabic yourself and decide. Output one object per input line:

| Field | Content |
| --- | --- |
| `id` | Copied |
| `verdict` | `"corrected"` if the checker was right in whole or part; `"original stands"` if the original was right |
| `paraphrase` | The corrected English paraphrase (1–3 sentences, faithful, neutral); the original if it stands |
| `scope`, `caliph`, `province`, `tendency`, `year_AH` | Corrected values (or the original values) |
| `instrument`, `persons` | Corrected lists |
| `explanation` | One or two sentences: what was wrong, with the Arabic words that show it |

## Job 2: group rows into events

The first input line describes the slice (caliph, theme, province). Every other line is one census row: `id`, `scope` (in = the caliph acted; context = no act by the caliph), `source`, `transmitter`, `year_AH` (the event's own date if the report gives one), `annal_year` (where the compiler filed it), `province`, `persons`, `instrument`, `tendency`, `flag`, `label` and `paraphrase`.

An **event** is one thing that happened or was decided: one appointment, one removal, one letter, one ruling, one complaint and its handling, one confrontation with a critic. Rows that report the same event, from the same or different sources, form one event. A general saying or standing practice that several rows report ("Umar used to …") is also one event.

Group **every** row into exactly one event. A row that matches no other row is an event on its own. Do not force unrelated rows together: when in doubt, keep them apart.

Output one object per event:

| Field | Content |
| --- | --- |
| `event_id` | The batch name, a dash, and a running number: e.g. `EV-UTH-OFF-Kufa-01-E07` |
| `label` | Short neutral name, e.g. "Removal of al-Walid ibn Uqbah from Kufa" |
| `caliph` | `"Umar"`, `"Uthman"` or `"both"` |
| `province` | From the controlled list |
| `year_AH` | Best year or range supported by the rows; `"undated"` if none |
| `year_basis` | `"stated in a report"`, `"annal placement only"` or `"none"` |
| `caliph_acted` | `true` if at least one row reports an act, decision or statement by the caliph; else `false` |
| `instruments` | List: the instruments the rows report for this event |
| `persons` | List of the officials, critics and envoys involved |
| `row_ids` | List of all row ids in the event |
| `versions` | `"single report"`, `"agree"` or `"differ"` |
| `differences` | If the versions differ: on what (who acted, why, when, what was done), naming the row ids on each side. Else `""` |
| `summary` | 1–3 neutral sentences on what the rows report, with attribution where versions differ |

## Job 3: tenure lists of officials

The first input line describes the slice (provinces, caliph). Every other line is one census row about an appointment, removal, rotation, inspection, complaint or the like.

Build the list of **tenures**: one object for each period in which a named person is reported to hold a named post in the province under this caliph. Include governors, commanders of garrison towns, treasurers and tax officials, judges, and secretaries, and for Madinah the deputies, treasury keepers, judges and secretaries.

| Field | Content |
| --- | --- |
| `tenure_id` | The batch name, a dash, and a running number |
| `province` | From the controlled list |
| `post` | `"governor"`, `"war and prayer"`, `"revenue or treasury"`, `"judge"`, `"secretary"`, `"deputy"`, `"other"` (say what in `notes`) |
| `person` | Name without diacritics |
| `caliph` | Under whom the tenure is reported |
| `appointed_by` | `"Umar"`, `"Uthman"`, `"Abu Bakr"`, `"inherited from predecessor"`, or `"not stated"` |
| `start_year`, `end_year` | As the rows state; `"not stated"` if they do not |
| `how_left` | `"removed"`, `"died or killed"`, `"resigned"`, `"transferred"`, `"still in post at the caliph's death"`, `"not stated"` |
| `reason_reported` | The reason the rows give for the appointment or the departure, with attribution; `""` if none |
| `relation_reported` | Any kinship or tie to the caliph **that a row states**; `""` otherwise. Do not supply kinship from memory |
| `complaints_or_checks` | Complaints, inspections, audits, summonses or reprimands the rows report during the tenure, each with its row ids; `""` if none |
| `conflicts` | Where rows disagree about this tenure (who, when, why), with the row ids on each side; `""` if none |
| `row_ids` | List of the rows that support the tenure |
| `notes` | Anything else |

If rows give two different accounts of who held a post at the same time, write both tenures and describe the disagreement in `conflicts`.
