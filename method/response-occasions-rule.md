# From encounters to occasions (module R): the rule

Written 29 Nov 2026, while the full reading of module R was running and **before any count by caliph had been drawn up** (of responses or of anything else). It follows the design's rule that the unit of count is the occasion, not the report (`analysis/round4-leading-design.md`, section 8), and does for what is told what `method/sound-occasions-rule.md` did for the sound reports.

## Why it is needed

The census groups parallel reports into events, but one exchange is often told in several events (the oversight reading found 146 events for 89 occasions). An exchange told many times must count once, or the much-told episodes would weigh more than the others.

## What is counted at all

An encounter of the first reading is kept if:

- `while_caliph` is `yes` or `unclear`;
- its Arabic quotation was found in the passage (`quote_status` is `exact` or `near`). An encounter whose quotation was not found is left out and listed, unless the lead reads the passage and records that the encounter stands (`analysis/focal/response-settled.csv`, with a reason; a reader's own file is never changed).

The first reading is the reading of record. The second readings measure agreement and change no code.

## Step 1: tellings inside one event (by script)

Inside one event, encounters of the same caliph that carry the same `occasion_key`, name the same person **in the same words** (capitals and stops apart) and have the same kind of matter (list C) are tellings of one exchange (`score_response_second.same_exchange`, with its tests). The sheet asks the reader to write such tellings apart when they differ in a code. Anything less sure (a shorter form of a name, a telling that puts the matter under another kind) is left to step 2.

*Amended 29 Nov 2026, after the trial of the settled sheet on batches R02 and R03 and before any count by caliph.* The first wording asked only for a name word in common and did not ask for the same kind of matter. In batch R02 it would have joined a man with the bystanders who spoke to the caliph about him, because the reader had given both the key of the one happening and both names held the man's name. The sheet makes one encounter for each person and each kind of matter, so both must be the same before a script may join two encounters. A wrong join made by script is seen by no one; a join left undone goes to step 2, where it is made by readers and measured.

## Step 2: one exchange told in several events (two blind readings, then a script)

Whether two encounters in different events tell the same exchange is a judgement about wording, names written in more than one way, and circumstance. It is not made by the lead, who knows what the paper asks. It is made by readers that have only a short instruction sheet and the list.

- For each caliph, the encounters left after step 1 are listed with an id, the person, who brought the matter, the reader's key, the summary and the Arabic quotation. The list is sorted by the person's name so that tellings of one exchange stand near each other. It holds no event id, no source and no code from the three lists.
- A reader marks the groups of encounters that tell **the same exchange**: the same person (or group), raising the same matter, on the same occasion. Tellings may differ in detail and even in what the caliph is said to have done; they are still one exchange. Two exchanges of the same person on different occasions, or about different matters, are not joined.
- Each list is read twice, by two readers that do not see each other's work (`method/response-join-instructions.md`).
- **The try-outs, and what they settled (29 Nov 2026, before the real joining and before any count by caliph).** The joining sheet and its tool were tried three times on a short list made from an unfinished reading (56 entries; the groups were used for nothing). Under the first sheet a Claude Sonnet 5.5 reader joined entries about different persons of one episode in four of its ten groups. The sheet was tightened (version 1.1: one person, one matter, one occasion, the person first and absolute; each group names its one person). Under it the same model made no such join but still merged two occasions of one man (sent to Syria; later sent to al-Rabadhah). A Claude Opus 5.5 reader under the same sheet did neither. **The joining readings are therefore made by Claude Opus 5.5**, each as a session of its own that is given only the sheet and the list.
- **A pair is not applied if its two entries stand in one event and differ in the kind of matter** (`response_occasions.allowed`). The first reader had both passages before him and wrote two encounters, as the frozen sheet asks for each kind of matter in one exchange; a joining reader, who sees no code, cannot know that. Such pairs are listed in the report of the joining.
- **Occasions are the groups of the first joining reading**, closed over its pairs (if A is joined with B and B with C, the three are one occasion). Agreement between the two joining readings is reported as the share of joined pairs they have in common.
- **Three other counts are given beside it, fixed before any count by caliph:** with only the pairs both joining readings made (fewer joins), with every pair either of them made (more joins), and with no joining across events at all (every event's exchanges counted). If a result holds in one of the four and not in the others, the paper says so.

## Step 2b: exchanges into cases (two more blind readings, then a script)

*Added 29 Nov 2026, when the joining readings were in and before any count by caliph.*

The joining readings join the tellings of one exchange. They leave the stages of one case apart, as their sheet tells them to (one meeting, letter or hearing). So the trial of one governor for drinking, told in twelve events, still stood in nine occasions after step 2: the letter from his province in one, the hearing of the witnesses in another, the penalty in a third. The oversight reading of an earlier step (`analysis/oversight-occasions.json`) had counted that trial as one occasion, and that is what the design means by an occasion. Of fifteen occasions of that earlier reading whose official is named in two or more of the events read here, ten stood in more than one occasion after step 2 (`analysis/focal/join/join-report.md`; some rightly, where the pieces are exchanges with other persons). A much-told case would weigh several times over.

- For each caliph the occasions of the first joining reading are listed with their person, who brought the matter and what their tellings say in English. The list holds no Arabic, no event, no source and no code.
- A case reader marks the occasions that are **one case: one person, one matter, one proceeding**, from the time the matter reaches the caliph to what he does about it (`method/response-case-instructions.md`). A later proceeding, another matter, the person's own objection to the decision, and exchanges with other persons of the episode stay apart.
- Each list is read twice by readers that do not see each other's work (Claude Opus 5.5, as in step 2; the sheet and the tool were tried once on a short list first).
- **Cases are the groups of the first case reading.** Occasions of the two caliphs are never merged, and two occasions that hold entries of one event under two kinds of matter are not merged (`response_occasions.merge_cases`).
- **Both levels are counted, and the case is reported first**: it is the unit the design set. The count by exchange is the finer one beside it. A difference between the two caliphs is reported as holding only if it is there at both levels.

## Step 3: the codes of an occasion, in each way of counting (by script)

An occasion holds one or more tellings, each with its rows and its codes.

- **The three ways of counting are taken at the telling**, from the rows that tell it (`method/scripts/ways.py`): all; without what Sayf ibn Umar alone tells; strict (at least one row with a named transmitter outside Sayf, al-Waqidi and Abu Mikhnaf and no chain through them).
- In a given way, an occasion is counted if at least one of its tellings is kept in that way. Its response is then **the response that stands latest in list D among the tellings kept** ("no response reported" ranks below every answer), and its kind of person, matter and fixed-penalty mark are those of that same telling (the first such telling in the order of the readers' lines, if several share the response). This is the rule of the frozen sheet for two answers in one exchange, and of `method/sound-occasions-rule.md` for two tellings. It is called here the count **by the firmest telling**.
- So one occasion can have different responses in different ways of counting: where the firmer telling rests only on a weak route, the strict count takes the other telling.
- **Every table is drawn up a second time by the gentlest telling**: the response that stands earliest in list D among the tellings kept that give an answer, with the other codes of that telling. *Added 29 Nov 2026, before any count by caliph.* The reason: the two records differ in how often one exchange is told, and a rule that takes the firmest telling gives a much-told exchange more chances of being coded firm (a rule that took the gentlest would do the reverse). Neither is the true answer; the two bracket it. **A difference between the two caliphs is reported as holding only if it has the same direction by the firmest and by the gentlest telling.** Where it has not, the paper says that the answer depends on which telling is followed.
- For each caliph the tables also give the number of occasions of which both a gentler answer (1 to 3 of `analysis/leading-terms.md`) and a firmer one (4 to 6) are told, and the mean number of tellings of an occasion.
- The caliph of an occasion is the caliph of its encounters. Encounters of the two caliphs are never joined.

## Step 4: the table

Response by caliph inside each situation (kind of person by matter), in each of the three ways; a situation in which either caliph has fewer than eight occasions is printed as "too few to compare" (design, section 8; `analysis/leading-terms.md`). Fixed penalties are set apart. No situation is formed, split or merged after the table is seen.

Made exact on 29 Nov 2026, when the tool was written (`method/scripts/response_tables.py`, tried on made-up cases only) and before any count by caliph:

- **What the eight are.** A situation is compared only if each caliph has at least eight occasions in it whose response is on one of the two sides: gentler (responses 1 to 3 of `analysis/leading-terms.md`) or firmer (4 to 6). A plain refusal and an answer not reported are printed beside them and enter no share, as the terms file sets them apart.
- **What is compared.** The share of firmer answers among the occasions on the two sides, for each caliph, with Fisher's exact test (two-sided) as a rough guide and no more: the occasions are not a random sample of anything.
- **A fixed penalty.** An occasion any of whose tellings kept tells a penalty fixed by the law is set apart in every table, whichever telling is taken.
- **The margins.** Beside the situations the tables give the same count by the kind of person alone and by the matter alone, under the same floor of eight. These compare less like with like, and are named so wherever they are used. The count of all situations together is printed for the record and is not a finding about the two men: it sets two unequal records side by side.
- **Four joinings, three ways, two tellings.** The main count is by the first joining reading. Every table is repeated with only the pairs both joining readings made (fewer joins), with every pair either of them made (more joins) and with no joining across events, in each of the three ways of counting, by the firmest and by the gentlest telling. The last table shows, for each situation that can be compared, which caliph has the higher share of firmer answers in every count.
- **Without the siege.** One count more, by the first joining reading: without the events dated to year 35 and to no other year in `analysis/periods.csv` (88 of the 286 events of Uthman that were read; no event of Umar). *Added 29 Nov 2026, before any count by caliph.* The reason: nothing in Umar's reign is like the siege of Uthman's house. Many of its exchanges are with men who offer to defend the caliph, and by the frozen sheet an offer of help that he declines with his reason falls in the same situation as a Companion's objection to a measure. A difference that is there only with the siege year is said to be so. With the level of the case (step 2b) the counts are these: by exchange under four joinings (the first joining reading; the pairs both made; the pairs either made; none across events) and without the siege year; by case under three (the first case reading; the pairs both case readings made; the pairs either made) and without the siege year. Nine, each in three ways of counting and by two tellings: fifty-four counts.
- **What "like for like" cannot mean here.** A situation is a kind of person and a kind of matter, each from a list of five. Inside one situation the exchanges still differ: an objection and a piece of unasked advice are both "a measure of the caliph". The paper says so and claims no more likeness than the lists give.
- **The order of work.** The tool is not run on the real files until the reading is checked and joined. Its option `--check` builds everything and prints only totals that are not split by caliph.

## What this rule cannot do

- A joining reader can miss a pair or join two exchanges that are alike. The second joining reading measures how often.
- The joining readers see the summaries, which say what the caliph did. They are told that tellings may differ in the answer; a reader may still be less ready to join two tellings whose answers differ. The count "with no joining across events" is the check on that.
- Unnamed persons ("a man", "a woman") can be joined only by what the summaries tell.
