# Reading reports for how a caliph answered a person (module R)

Version 1.0, frozen 29 Nov 2026: it is changed no more. It was settled after a pilot and then tried on two batches, each read twice. What the pilot and the trial changed is listed at the end.

## What this job is

You are given passages in Arabic from early books of history and tradition. They tell of two caliphs, Umar ibn al-Khattab and Uthman ibn Affan (may God be pleased with them). The passages are grouped into **events**: the passages of one event tell one happening, or happenings closely tied together, often in different words by different narrators.

For each event you say whether the passages show an **encounter**: someone puts something to the caliph, or someone's conduct is taken up before him, and the passages tell what he did or said in answer, or tell no answer. For each encounter you record whom it was with, what it was about and what the caliph did, each on a fixed list.

You record what the passages say. You do not judge the two men. You do not weigh the reports: some are weak, and that is weighed elsewhere. You add nothing from memory.

## What you are given

One or two text files, the parts of your batch. In them each event has a code (for example `R07-03`). Under the code stand its passages, each headed by the id of its row (for example `R01234`); where one passage is listed under several rows, the heading names them all. The lines are broken for reading only.

- Read every part file with the Read tool, **all in one message**, then work from what you read.
- A passage usually opens with its chain of narrators ("حدثني ... عن ... قال"). The chain is not part of the happening.
- A passage may tell more than one happening. Read each passage to its end, and log every encounter it holds with either of the two caliphs. Everyone who puts something to the caliph gets an encounter, even if the passage gives him a single line.
- Work only from the passages. Do not use what you know of these happenings from elsewhere, even when you recognise the episode: if the passages do not say it, it is not there. The one thing you may bring is what is commonly known about **who a named person is** (that he was a Companion of the Prophet, or governor of a province), and only to choose the kind of person.
- Open no other file.

## What you write

One JSON object per line (JSONL, UTF-8): one line for **every** event of the part, in the order of the part. Write the lines of each part to the output file named for it: **one Write call for each part, each in a message of its own**, part 1 first.

| Field | What to write |
|---|---|
| `item` | the event's code |
| `encounters` | a list of the encounters the passages show (fields below); `[]` if there is none |
| `why_none` | `""` if there is an encounter. If there is none: what the passages tell instead, in 20 words at most |
| `cautions` | `""`, or what a user of the line must know, in 30 words at most: two passages that contradict each other, a pronoun that can be read two ways, a doubt about a code |

The shape of a line (two examples; the dots stand for your text):

```
{"item": "R07-03", "encounters": [{"caliph": "...", "while_caliph": "yes", "person": "...", "person_kind": "...", "matter": "...", "response": "...", "fixed_penalty": "no", "brought_by": "", "brought_by_kind": "", "rows": ["R01234", "R01240"], "summary": "...", "key_quote_arabic": "...", "key_quote_row": "R01234", "key_quote_translation": "...", "occasion_key": "..."}], "why_none": "", "cautions": ""}
{"item": "R07-04", "encounters": [], "why_none": "The caliph appoints a governor; no one puts anything to him.", "cautions": ""}
```

### What an encounter is

All four must be in the passages:

1. **A caliph**: Umar or Uthman, at a time when he is caliph.
2. **A person**: a particular person or group, named or described ("a man of the Banu Asad", "the delegation of Kufa").
3. **A matter that the person raises or causes.** He objects to something the caliph did or means to do; or criticises the caliph; or complains of an official; or gives advice the caliph did not ask for, or advice against what the caliph intends; or asks for something. **Or** his own conduct is taken up: an official is accused or complained of; a governor writes about a man who speaks against him; a man is brought in for something he did; the caliph himself learns of something a particular person did and takes it up with him.
4. **It reaches the caliph**: it is said to him, written or sent to him, done before him, reported to him, or seen or learnt by him.

What the caliph then does or says is his response. If the passages tell none, the encounter is still logged, with the response `no response reported`.

These are **not** encounters:

- people object, complain or criticise among themselves, and nothing in the passage reaches the caliph;
- the caliph acts with no one having put anything to him and with no fault found in a particular person (he appoints, removes, writes an order, makes a speech, gives a ruling). A removal or an order is an encounter only if the passage says that it followed something that person did or was accused of;
- he asks for advice, and no one advises against something he has done or has said he intends. This is not an encounter whether he then follows the advice or not;
- a question of law or worship is put to him and he answers it, unless the question is an objection to something he did;
- something said to him or done by him when he was not yet caliph;
- fighting, and dealings with an enemy in the field.

### Whom the encounter is with

The **person** of an encounter is the one the caliph's response is about:

- the one who objects, criticises, advises or asks, when the response is the caliph's answer to him;
- **the one whose conduct is at issue**, when a person's conduct is complained of, reported or taken up: the official who is accused; the man a governor writes about. The response is then what the caliph does about that person, and whoever brought the matter is named in `brought_by`.

Three rules that follow from this:

- **When an official is complained of, the official is the person.** A demand that an official be removed or replaced is a complaint about him: he is the person, and those who demand it are named in `brought_by`. If the passage also tells what the caliph said or did **to those who complained**, apart from acting on their complaint or not (he questions them, thanks them, rebukes them, punishes them), write a second encounter with them as the person.
- **A spokesman belongs to the group he speaks for**: name him with the group in `person`. An official who sends on a request or an objection of his men or of his province is himself the person.
- **`brought_by` is filled only when a person's conduct is complained of or reported by someone else.** For an objection, advice or a request it stays empty.

### One encounter or several

- One encounter for each person (or group speaking together) and each kind of matter (list C) in one exchange. Several points of one kind raised in one sitting, each answered, are **one** encounter: name the points in `summary`.
- People who speak together to one effect are one person: name them all in `person`.
- Different people who put different things, or the same person at different times, are different encounters.
- **Two passages that tell the same exchange.** If they agree on your codes, write one encounter and list in `rows` every row that tells it. If they differ in a way that changes a code (one has him forgive, the other punish), write an encounter for each telling, each with the rows that tell it so, give them the same `occasion_key`, and say in `cautions` that the tellings differ.

### The fields of an encounter

| Field | What to write |
|---|---|
| `caliph` | `Umar` or `Uthman`: the caliph who is answering |
| `while_caliph` | `yes`; or `unclear` if nothing in the passage shows whether he was caliph yet. If the passage shows that he was not, it is not an encounter |
| `person` | the person or group, in English letters, as the passage names them, 12 words at most |
| `person_kind` | one value from list B |
| `matter` | one value from list C |
| `response` | one value from list D |
| `fixed_penalty` | `yes` if the response is a penalty that the law fixes (for example the lashes for drinking wine), carried out as such; otherwise `no` |
| `brought_by` | who complained of the person or reported him to the caliph, in English letters; `""` if no one else did, or if the passage does not say |
| `brought_by_kind` | the kind of the one named in `brought_by`, from list B; `""` if `brought_by` is empty |
| `rows` | a list of the ids of every row whose passage tells this encounter in this way |
| `summary` | one or two plain sentences, 45 words at most: who puts what to the caliph (or whose conduct is taken up, and by whom), and what the caliph does or says, with his reason if the passage gives it |
| `key_quote_arabic` | 6 to 30 words in a row, copied exactly from one of the passages in `rows`, without the vowel marks, with nothing left out and nothing added: the words that show the caliph's response. If no response is reported, the words that show the matter reaching him |
| `key_quote_row` | the id of the row the words are copied from |
| `key_quote_translation` | a close English translation of those words |
| `occasion_key` | a short key for the happening, lower-case English words joined by hyphens (letters a to z, digits and hyphens only), so that tellings of one happening in different events can be joined later (for example `kufa-delegation-complains-of-governor`) |

Values of the lists are written exactly as they stand below, with their article (`a petitioner`, not `petitioner`).

## List B: the kind of person (for `person_kind` and for `brought_by_kind`)

The kind says **who the person is**, not what he does in this exchange; what he does is said by list C. Take the first that fits.

1. `an official`: a man who holds an office under the caliph at the time (governor, commander, judge, collector of taxes or alms, treasurer, envoy) and who speaks, asks or is accused as the holder of that office.
2. `a Companion who objects or advises`: a Companion of the Prophet, or one of the Prophet's wives, who is not acting in an office. **Every such Companion is of this kind, whatever he puts to the caliph**: an objection, advice, a complaint, a request, an offer of help.
3. `a critic from the provinces`: a person or group of a garrison town or a province (Kufa, Basra, Egypt, Syria and the like), not an official and not known as a Companion, who objects, criticises, complains or makes demands of the caliph, or who is reported to the caliph for speaking or acting against him or against his official. Men who have come to Madinah against the caliph are of this kind, whatever they ask of him.
4. `a petitioner`: anyone else who asks the caliph for something (a grant, a post, leave to do something, help, the righting of a wrong done to him) and does not object to the caliph.
5. `other`: none of these: for example a man of Madinah who is not known as a Companion and objects or advises, a man brought before the caliph for an offence, a captive.

## List C: the matter

Take the first that fits. Where a governor or another person reports someone to the caliph, the matter is what that someone is reported for.

1. `an alleged fault of an official`: the conduct of an office-holder is what is at issue. Others accuse him, complain of him or demand his removal; or the caliph himself finds fault with something he did; or people are reported to the caliph for what they said or did against that official.
2. `a criticism of the caliph himself`: the person faults the caliph's own character, way of life, justice or right to rule in general terms, or demands that he repent or give up his office; or the person is reported to the caliph for speaking or working against him. A fault found with one particular decision is the next value, not this one.
3. `a measure of the caliph`: the person objects to, or advises against, a particular thing the caliph has decided, done, ordered or intends (an appointment or removal, a grant, a ruling, a penalty, a policy); or, unasked, urges a course on him: advice, a suggestion, an offer to act for him. An official who objects to an order given to him, or refuses it, is objecting to a measure.
4. `a request`: the person asks the caliph for something, for himself or for others (a grant, a post, leave to do something, help, mercy, pardon), with no objection to what the caliph has done. An apology is a request for pardon.
5. `other`: none of these: for example a person's own offence or conduct that does not touch the caliph, his measures or his officials; a quarrel between two parties brought to him for judgement.

## List D: what the caliph does

`accepts and changes` | `explains or persuades` | `lets pass or pardons` | `declines` | `rebukes` | `penalises or exiles` | `removes from office` | `no response reported`

- `accepts and changes`: he grants what is asked, takes the advice, or gives way to the objection.
- `explains or persuades`: he answers with his reason or his defence, even sharply, whether he then holds to his course or refuses a request. When an official is accused and the caliph defends him, it is this.
- `lets pass or pardons`: he hears it and takes no step against the person, or forgives a fault. When an official is accused and the caliph keeps him and does nothing to him, it is this.
- `declines`: he refuses a request or does not act on advice, with no reason given and no rebuke.
- `rebukes`: he blames the person himself (calls him wrong, a liar, a troublemaker) or threatens him, in words, with no penalty.
- `penalises or exiles`: he strikes, flogs, imprisons or fines the person, takes wealth from him, cuts off his stipend, or sends him away to another place against his wish.
- `removes from office`: he dismisses the person from his post.
- `no response reported`: the matter reaches him and the passages tell no answer; or they tell only that he looked into it (sent someone to ask, summoned the person, questioned him, put him on oath) and not what he then did. Say in `summary` how he looked into it.

Rules for the response:

- It is the caliph's own: what he does, says or orders. What an official or a member of his household does without his order is not his response; note it in `cautions`.
- Take the response the passage shows, not what a narrator says about the caliph's character.
- **If he does two things to the same person in one exchange, take the one that comes later in list D** and name the other in `summary`.

## Manners

Both men are Companions and Rightly Guided Caliphs. Write the summaries plainly and respectfully: say what the passage says was done, never that it was wrong or right. Use no words of blame or praise of your own.

## When you have written the files

Reply with: the number of lines written in each part; the number of encounters; and, with their item codes, every case that the sheet did not foresee or that you could not place with confidence. Do not run any check: it is run for you.

## What the pilot changed (29 Nov 2026)

Three batches (47 events) were read twice under the first draft, version 0.9, by readers that had only the draft and the passages. The two readings agreed on whether an event holds an encounter in all 47 events; on the paired encounters they agreed on the response in 90%, on the matter in 88% and on the kind of person in 83%. The changes below answer the disagreements. They were made before the full reading, and no count by caliph had been drawn up.

1. List B now says who the person is, not what he does in the exchange. Under the first draft the readers split on Companions who ask for something or offer help, and on men who have come against the caliph and make a demand.
2. A demand that an official be removed or replaced is a complaint about him, and he is the person.
3. The caliph taking up a person's conduct on his own knowledge is an encounter; a removal or an order with no fault named is not.
4. A spokesman belongs to his group; an official who sends on a request of his men is himself the person; `brought_by` is only for conduct complained of or reported.
5. List C: unasked advice, a suggestion or an offer to act is `a measure of the caliph`; so is an official's own objection or refusal; a person reported for speaking or working against the caliph falls under `a criticism of the caliph himself`; an apology is `a request`; the matter of a reported person is what he is reported for.
6. List D: `explains or persuades` covers a sharp answer; `rebukes` needs blame of the person or a threat; questioning or putting on oath alone is `no response reported`.
7. Every person who puts something to the caliph in a passage gets an encounter, even on a single line.
8. Form: the summary may run to 45 words.

## What the trial changed (29 Nov 2026)

The settled sheet (version 0.95) was tried on two of the pilot's batches (34 events), each read twice by readers that had only the sheet and the passages. On those batches the two readings agreed on the kind of person in 93% of the paired encounters (81% under the first draft), on the matter in 93% (83%), on the two together in 88% (67%) and on the response in 88% (89%). One point was then made plain, and the sheet frozen:

1. Advice that the caliph asked for is not an encounter, whether he follows it or not, unless it is advice against something he has done or has said he intends. The sheet had said this only of advice that he takes; in one event (a consultation whose advice was not followed) three readings of four had logged no encounter and one had logged one.

No count by caliph had been drawn up.
